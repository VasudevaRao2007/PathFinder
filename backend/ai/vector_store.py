"""FAISS vector store with persistent index, metadata management, and filtered similarity search."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

logger = logging.getLogger("travel_planner.vector_store")

try:
    import faiss  # type: ignore

    FAISS_AVAILABLE = True
    FAISS_IMPORT_ERROR: str | None = None
except Exception as exc:
    faiss = None  # type: ignore
    FAISS_AVAILABLE = False
    FAISS_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"
    logger.warning("FAISS unavailable (%s); using NumPy exact cosine fallback.", FAISS_IMPORT_ERROR)


@dataclass
class DocumentChunk:
    """Single indexed knowledge chunk with preserved source metadata."""

    chunk_id: str
    text: str
    source: str
    category: str = "general"
    city: str = ""
    state: str = ""
    metadata: dict[str, Any] | None = None


class FAISSVectorStore:
    """Manages a persistent FAISS cosine-similarity (IndexFlatIP) vector index (with NumPy fallback if FAISS DLL is blocked)."""

    def __init__(self, index_dir: Path | str, dimension: int = 384) -> None:
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.dimension = dimension
        self.index_path = self.index_dir / "travel.index.faiss"
        self.vectors_npy_path = self.index_dir / "travel.vectors.npy"
        self.meta_path = self.index_dir / "travel.metadata.json"
        self.manifest_path = self.index_dir / "travel.manifest.json"
        self.chunks: list[DocumentChunk] = []
        self.manifest: dict[str, Any] = {}
        self._np_vectors: np.ndarray = np.zeros((0, self.dimension), dtype=np.float32)
        self.index: Any = faiss.IndexFlatIP(self.dimension) if FAISS_AVAILABLE else None

    @property
    def backend(self) -> str:
        return "faiss" if FAISS_AVAILABLE else "numpy_cosine_fallback"

    @property
    def status(self) -> dict[str, Any]:
        return {
            "backend": self.backend,
            "faiss_available": FAISS_AVAILABLE,
            "faiss_error": FAISS_IMPORT_ERROR,
            "dimension": self.dimension,
            "size": self.size,
        }

    @property
    def size(self) -> int:
        return len(self.chunks)

    def _ntotal(self) -> int:
        if FAISS_AVAILABLE and self.index is not None:
            return int(self.index.ntotal)
        return int(self._np_vectors.shape[0])

    def reset(self, dimension: int | None = None) -> None:
        """Clear in-memory index and metadata."""
        if dimension is not None:
            self.dimension = dimension
        self.chunks = []
        self._np_vectors = np.zeros((0, self.dimension), dtype=np.float32)
        self.index = faiss.IndexFlatIP(self.dimension) if FAISS_AVAILABLE else None

    def add_chunks(self, chunks: list[DocumentChunk], embeddings: np.ndarray) -> None:
        """Add document chunks and matching normalized float32 embeddings to the vector store."""
        if not chunks:
            return
        vecs = np.asarray(embeddings, dtype=np.float32)
        if vecs.ndim != 2 or vecs.shape[0] != len(chunks):
            raise ValueError("Embeddings shape must match number of chunks.")
        if vecs.shape[1] != self.dimension:
            if self._ntotal() == 0:
                self.reset(dimension=int(vecs.shape[1]))
            else:
                raise ValueError(
                    f"Embedding dimension mismatch: expected {self.dimension}, got {vecs.shape[1]}"
                )
        if FAISS_AVAILABLE and self.index is not None:
            self.index.add(vecs)
        else:
            self._np_vectors = (
                vecs if self._np_vectors.shape[0] == 0 else np.vstack([self._np_vectors, vecs])
            )
        self.chunks.extend(chunks)

    def remove_by_source(self, source: str) -> int:
        """Remove all chunks matching `source` and compact the index; returns count removed."""
        keep_indices = [i for i, c in enumerate(self.chunks) if c.source != source]
        removed = len(self.chunks) - len(keep_indices)
        if removed == 0:
            return 0

        kept_chunks = [self.chunks[i] for i in keep_indices]
        if FAISS_AVAILABLE and self.index is not None:
            if keep_indices:
                kept_vecs = np.vstack([self.index.reconstruct(i) for i in keep_indices]).astype(
                    np.float32
                )
            else:
                kept_vecs = np.zeros((0, self.dimension), dtype=np.float32)
            self.reset(dimension=self.dimension)
            if kept_chunks:
                self.add_chunks(kept_chunks, kept_vecs)
        else:
            kept_vecs = (
                self._np_vectors[keep_indices]
                if keep_indices
                else np.zeros((0, self.dimension), dtype=np.float32)
            )
            self.chunks = kept_chunks
            self._np_vectors = kept_vecs
        return removed

    def save(self, manifest: dict[str, Any] | None = None) -> None:
        """Persist vector index and JSON metadata to disk."""
        if FAISS_AVAILABLE and self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
        else:
            np.save(str(self.vectors_npy_path), self._np_vectors)

        serialized = [asdict(c) for c in self.chunks]
        self.meta_path.write_text(json.dumps(serialized, ensure_ascii=False), encoding="utf-8")
        if manifest is not None:
            self.manifest = manifest
        self.manifest["chunk_count"] = self.size
        self.manifest["vector_store"] = self.status
        self.manifest_path.write_text(
            json.dumps(self.manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def load(self) -> bool:
        """Load persisted vector index and metadata from disk; return True if loaded."""
        if not self.meta_path.exists():
            return False

        if FAISS_AVAILABLE:
            if not self.index_path.exists():
                return False
            loaded_index = faiss.read_index(str(self.index_path))
            self.index = loaded_index
            self.dimension = int(loaded_index.d)
        else:
            if not self.vectors_npy_path.exists():
                return False
            self._np_vectors = np.load(str(self.vectors_npy_path), allow_pickle=False).astype(np.float32)
            if self._np_vectors.ndim == 2 and self._np_vectors.shape[1] > 0:
                self.dimension = int(self._np_vectors.shape[1])

        raw_meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
        self.chunks = [DocumentChunk(**item) for item in raw_meta]
        if self.manifest_path.exists():
            self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        return True

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 5,
        city: str | None = None,
        category: str | None = None,
        min_score: float = 0.05,
    ) -> list[dict[str, Any]]:
        """Search vector index with exact pre/full-scan filtering on city and category."""
        total = self._ntotal()
        if total == 0 or not self.chunks or top_k <= 0:
            return []

        q = np.asarray(query_vector, dtype=np.float32)
        if q.ndim == 1:
            q = q.reshape(1, -1)
        if q.shape[1] != self.dimension:
            return []

        city_norm = city.strip().lower() if city else ""
        cat_norm = category.strip().lower() if category else ""
        has_filter = bool(city_norm or cat_norm)

        fetch_k = total if has_filter else min(total, top_k)

        if FAISS_AVAILABLE and self.index is not None:
            raw_scores, raw_indices = self.index.search(q, fetch_k)
            score_list = raw_scores[0]
            index_list = raw_indices[0]
        else:
            sims = (self._np_vectors @ q.T).ravel()
            if has_filter:
                top_indices = np.argsort(-sims)
            else:
                top_indices = np.argsort(-sims)[:fetch_k]
            index_list = top_indices
            score_list = sims[top_indices]

        results: list[dict[str, Any]] = []
        for score, idx in zip(score_list, index_list):
            idx_int = int(idx)
            if idx_int < 0 or idx_int >= len(self.chunks):
                continue
            if float(score) < min_score:
                continue
            chunk = self.chunks[idx_int]
            if city_norm:
                chunk_city = chunk.city.strip().lower()
                if chunk_city:
                    if city_norm not in chunk_city:
                        continue
                elif city_norm not in chunk.text.lower():
                    continue
            if cat_norm and cat_norm not in chunk.category.lower():
                continue
            results.append(
                {
                    "chunk_id": chunk.chunk_id,
                    "score": round(float(score), 4),
                    "text": chunk.text,
                    "source": chunk.source,
                    "category": chunk.category,
                    "city": chunk.city,
                    "state": chunk.state,
                    "metadata": chunk.metadata or {},
                }
            )
            if len(results) >= top_k:
                break
        return results
