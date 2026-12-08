"""Retrieval-Augmented Generation (RAG) pipeline combining knowledge documents, Hugging Face embeddings, FAISS, and Groq."""

from __future__ import annotations

import hashlib
import json
import logging
import threading
import time
from collections import OrderedDict
from typing import Any

from ai.embeddings import EmbeddingService
from ai.groq_client import GroqClient, GroqError
from ai.vector_store import DocumentChunk, FAISSVectorStore
from config import Settings, get_settings

logger = logging.getLogger("travel_planner.rag")


def chunk_text(text: str, chunk_size: int = 650, overlap: int = 100) -> list[str]:
    """Split text into overlapping character chunks preserving paragraph/line boundaries when possible."""
    cleaned = text.strip()
    if not cleaned:
        return []
    safe_chunk = max(50, chunk_size)
    safe_overlap = max(0, min(overlap, safe_chunk // 2))
    if len(cleaned) <= safe_chunk:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    step = max(1, safe_chunk - safe_overlap)
    while start < len(cleaned):
        end = min(len(cleaned), start + safe_chunk)
        if end < len(cleaned):
            newline_pos = cleaned.rfind("\n", start + int(safe_chunk * 0.5), end)
            if newline_pos != -1:
                end = newline_pos
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(cleaned):
            break
        start = max(start + step, end - safe_overlap)
    return chunks


class RAGPipeline:
    """Indexes travel guides and datasets into FAISS and serves grounded retrieval + Groq synthesis."""

    def __init__(
        self,
        settings: Settings | None = None,
        embeddings: EmbeddingService | None = None,
        vector_store: FAISSVectorStore | None = None,
        groq_client: GroqClient | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.embeddings = embeddings or EmbeddingService(self.settings)
        self.vector_store = vector_store or FAISSVectorStore(
            index_dir=self.settings.faiss_index_dir,
            dimension=self.embeddings.dimension,
        )
        self.groq = groq_client or GroqClient(self.settings)
        self._cache_lock = threading.Lock()
        self._retrieval_cache: OrderedDict[tuple[str, int, str, str], tuple[float, dict[str, Any]]] = OrderedDict()
        self._cache_ttl_seconds = 300.0
        self._cache_max_entries = 256
        self._ensure_index_loaded()

    def _compute_kb_fingerprint(self) -> str:
        """Hash file paths, sizes, mtimes, embedding model, and vector backend to detect stale indexes."""
        h = hashlib.sha256()
        h.update(f"{self.embeddings.active_backend}:{self.embeddings.model_name}:{self.vector_store.backend}".encode("utf-8"))
        kb_dir = self.settings.knowledge_base_dir
        if kb_dir.exists():
            for p in sorted(kb_dir.rglob("*")):
                if p.is_file() and "faiss_index" not in p.parts:
                    stat = p.stat()
                    rel = p.relative_to(kb_dir).as_posix()
                    h.update(f"{rel}:{stat.st_size}:{int(stat.st_mtime)}".encode("utf-8"))
        return h.hexdigest()

    def _ensure_index_loaded(self) -> None:
        loaded = self.vector_store.load()
        current_fp = self._compute_kb_fingerprint()
        if (
            loaded
            and self.vector_store.manifest.get("fingerprint") == current_fp
            and self.vector_store.size > 0
            and self.vector_store.dimension > 0
        ):
            return
        self.build_or_update_index()

    def _load_knowledge_documents(self) -> list[DocumentChunk]:
        """Load markdown/text guides and structured dataset knowledge cards."""
        kb_dir = self.settings.knowledge_base_dir
        chunks: list[DocumentChunk] = []

        guides_dir = kb_dir / "guides"
        if guides_dir.exists():
            for path in sorted(guides_dir.glob("*")):
                if path.suffix.lower() not in {".md", ".txt"}:
                    continue
                content = path.read_text(encoding="utf-8")
                for idx, piece in enumerate(chunk_text(content)):
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"guide_{path.stem}_{idx}",
                            text=piece,
                            source=f"knowledge_base/guides/{path.name}",
                            category="travel_guide",
                            metadata={"filename": path.name, "chunk_index": idx},
                        )
                    )

        json_dir = kb_dir / "datasets" / "ai_trip_planner_datasets" / "json"
        if json_dir.exists():
            attractions_file = json_dir / "attractions.json"
            if attractions_file.exists():
                attractions = json.loads(attractions_file.read_text(encoding="utf-8"))
                for idx, item in enumerate(attractions):
                    if not isinstance(item, dict) or not item.get("name"):
                        continue
                    aid = item.get("attraction_id", f"row_{idx}")
                    text = (
                        f"Attraction: {item.get('name')} ({item.get('category', 'Landmark')}, {item.get('record_type', 'Landmark')}) in "
                        f"{item.get('city', '')}, {item.get('state', '')}. Best season: {item.get('best_season')}. "
                        f"Rating: {item.get('rating')}/5. Entry fee INR {item.get('entry_fee_inr_indian')} "
                        f"(Indian) / INR {item.get('entry_fee_inr_foreigner')} (Foreigner). "
                        f"Hours: {item.get('opening_time')}-{item.get('closing_time')}, "
                        f"Closed on: {item.get('closed_on')}. Tags: {', '.join(item.get('tags') or [])}. "
                        f"{item.get('description', '')}"
                    )
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"atr_{aid}",
                            text=text,
                            source="knowledge_base/datasets/attractions.json",
                            category="attraction",
                            city=str(item.get("city", "")),
                            state=str(item.get("state", "")),
                            metadata={"attraction_id": aid, "record": item},
                        )
                    )

            hotels_file = json_dir / "hotels.json"
            if hotels_file.exists():
                hotels = json.loads(hotels_file.read_text(encoding="utf-8"))
                for idx, item in enumerate(hotels):
                    if not isinstance(item, dict) or not item.get("name"):
                        continue
                    hid = item.get("hotel_id", f"row_{idx}")
                    text = (
                        f"Accommodation: {item.get('name')} ({item.get('brand', '')}, {item.get('category', '')}, "
                        f"{item.get('star_rating', '')}-star) in {item.get('area', '')}, {item.get('city', '')}, {item.get('state', '')}. "
                        f"Indicative price: INR {item.get('total_price_per_night_inr')}/night. "
                        f"Guest rating: {item.get('guest_rating')}/5. "
                        f"Amenities: {', '.join(item.get('amenities') or [])}. "
                        f"Rooms: {', '.join(item.get('room_types') or [])}."
                    )
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"htl_{hid}",
                            text=text,
                            source="knowledge_base/datasets/hotels.json",
                            category="accommodation",
                            city=str(item.get("city", "")),
                            state=str(item.get("state", "")),
                            metadata={"hotel_id": hid, "record": item},
                        )
                    )

        return chunks

    def build_or_update_index(self) -> dict[str, Any]:
        """Rebuild the vector index from all documents currently in knowledge_base."""
        chunks = self._load_knowledge_documents()
        if chunks:
            texts = [c.text for c in chunks]
            vectors = self.embeddings.embed_texts(texts)
            self.vector_store.reset(dimension=int(vectors.shape[1]))
            self.vector_store.add_chunks(chunks, vectors)
        else:
            self.vector_store.reset(dimension=self.embeddings.dimension)
        manifest = {
            "fingerprint": self._compute_kb_fingerprint(),
            "chunk_count": len(chunks),
            "embedding_status": self.embeddings.status,
        }
        self.vector_store.save(manifest=manifest)
        with self._cache_lock:
            self._retrieval_cache.clear()
        return manifest

    def add_knowledge_document(
        self,
        title: str,
        content: str,
        category: str = "travel_guide",
        city: str = "",
        state: str = "",
        persist_file: bool = True,
    ) -> dict[str, Any]:
        """Add or replace a knowledge document in the knowledge base and update the vector index."""
        safe_name = (
            "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in title.lower()).strip("_")
            or "custom_doc"
        )
        source = f"knowledge_base/guides/{safe_name}.md"
        if persist_file:
            guides_dir = self.settings.knowledge_base_dir / "guides"
            guides_dir.mkdir(parents=True, exist_ok=True)
            (guides_dir / f"{safe_name}.md").write_text(content, encoding="utf-8")

        self.vector_store.remove_by_source(source)

        pieces = chunk_text(content)
        new_chunks = [
            DocumentChunk(
                chunk_id=f"custom_{safe_name}_{i}",
                text=piece,
                source=source,
                category=category,
                city=city,
                state=state,
                metadata={"title": title, "chunk_index": i},
            )
            for i, piece in enumerate(pieces)
        ]
        if new_chunks:
            expected_dim = self.vector_store.dimension if self.vector_store.size > 0 else None
            vecs = self.embeddings.embed_texts([c.text for c in new_chunks], expected_dim=expected_dim)
            self.vector_store.add_chunks(new_chunks, vecs)
        self.vector_store.save(
            manifest={
                "fingerprint": self._compute_kb_fingerprint(),
                "chunk_count": self.vector_store.size,
                "embedding_status": self.embeddings.status,
            }
        )
        with self._cache_lock:
            self._retrieval_cache.clear()
        return {"added_chunks": len(new_chunks), "source": source, "total_chunks": self.vector_store.size}

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        city: str | None = None,
        category: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve relevant knowledge chunks from the vector store while preserving sources."""
        if not query or not query.strip():
            return {
                "empty": True,
                "results": [],
                "sources": [],
                "context_text": "",
                "message": "Empty retrieval query.",
                "embedding_backend": self.embeddings.active_backend,
            }

        safe_top_k = max(1, min(int(top_k), 50))
        cache_key = (
            query.strip().lower(),
            safe_top_k,
            (city or "").strip().lower(),
            (category or "").strip().lower(),
        )
        now = time.monotonic()
        with self._cache_lock:
            cached = self._retrieval_cache.get(cache_key)
            if cached and (now - cached[0]) < self._cache_ttl_seconds:
                self._retrieval_cache.move_to_end(cache_key)
                return cached[1]

        expected_dim = self.vector_store.dimension if self.vector_store.size > 0 else None
        q_vec = self.embeddings.embed_query(query, expected_dim=expected_dim)
        matches = self.vector_store.search(
            q_vec, top_k=safe_top_k, city=city, category=category, min_score=0.01
        )
        if not matches:
            return {
                "empty": True,
                "results": [],
                "sources": [],
                "context_text": "",
                "message": f"No knowledge base matches found for query '{query}'.",
                "embedding_backend": self.embeddings.active_backend,
            }

        sources = sorted({m["source"] for m in matches})
        context_lines = [
            f"[{i}] ({m['source']} | {m['category']} | {m['city'] or 'General'}) {m['text'][:320]}"
            for i, m in enumerate(matches, start=1)
        ]
        response = {
            "empty": False,
            "results": matches,
            "sources": sources,
            "context_text": "\n".join(context_lines),
            "message": f"Retrieved {len(matches)} relevant chunks.",
            "embedding_backend": self.embeddings.active_backend,
        }
        with self._cache_lock:
            self._retrieval_cache[cache_key] = (now, response)
            self._retrieval_cache.move_to_end(cache_key)
            while len(self._retrieval_cache) > self._cache_max_entries:
                self._retrieval_cache.popitem(last=False)
        return response

    def generate_grounded_response(
        self,
        query: str,
        system_role: str,
        top_k: int = 5,
        city: str | None = None,
        category: str | None = None,
        required_keys: list[str] | None = None,
    ) -> dict[str, Any]:
        """Retrieve context from the vector store and generate a grounded structured JSON response with Groq."""
        retrieval = self.retrieve(query=query, top_k=top_k, city=city, category=category)
        context_block = (
            retrieval["context_text"]
            if not retrieval["empty"]
            else "No matching knowledge-base documents were retrieved. State clearly what data is missing."
        )
        user_prompt = (
            f"User Query / Task:\n{query}\n\n"
            f"Retrieved Knowledge Context:\n{context_block}\n\n"
            "Ground your answer in the retrieved context above and clearly cite sources when used."
        )
        try:
            structured = self.groq.structured_completion(
                system_prompt=system_role,
                user_prompt=user_prompt,
                required_keys=required_keys,
            )
            return {
                "grounded_response": structured,
                "sources": retrieval["sources"],
                "retrieval": retrieval,
                "llm_used": True,
                "llm_error": None,
            }
        except GroqError as exc:
            return {
                "grounded_response": None,
                "sources": retrieval["sources"],
                "retrieval": retrieval,
                "llm_used": False,
                "llm_error": str(exc),
            }
