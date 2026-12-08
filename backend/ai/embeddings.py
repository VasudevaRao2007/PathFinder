"""Hugging Face embedding generator with local SentenceTransformer, HF Inference API, and deterministic offline fallback."""

from __future__ import annotations

import hashlib
import logging
import re
from typing import Any, Iterable

import numpy as np

from config import Settings, get_settings

logger = logging.getLogger("travel_planner.embeddings")

DEFAULT_DIMENSION = 384
HF_BATCH_SIZE = 32


def _normalize_rows(matrix: np.ndarray) -> np.ndarray:
    """L2-normalize embedding vectors so inner product equals cosine similarity."""
    if matrix.size == 0:
        return matrix.astype(np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms = np.where(norms == 0, 1.0, norms)
    return (matrix / norms).astype(np.float32)


def _deterministic_hash_embed(texts: list[str], dim: int = DEFAULT_DIMENSION) -> np.ndarray:
    """Deterministic local n-gram feature projection (offline fallback when HF API/models are unavailable)."""
    vectors = np.zeros((len(texts), dim), dtype=np.float32)
    for row_idx, text in enumerate(texts):
        cleaned = re.sub(r"[^a-z0-9\s]", " ", (text or "").lower())
        tokens = cleaned.split()
        ngrams: list[str] = list(tokens)
        for i in range(len(tokens) - 1):
            ngrams.append(f"{tokens[i]}_{tokens[i + 1]}")
        for tok in tokens:
            if len(tok) >= 4:
                for j in range(len(tok) - 2):
                    ngrams.append(tok[j : j + 3])
        if not ngrams:
            ngrams = ["empty"]
        for item in ngrams:
            digest = hashlib.blake2b(item.encode("utf-8"), digest_size=8).digest()
            val = int.from_bytes(digest, "little")
            idx = val % dim
            sign = 1.0 if (val >> 8) & 1 else -1.0
            vectors[row_idx, idx] += sign
    return _normalize_rows(vectors)


class EmbeddingService:
    """Generates normalized dense embeddings using Hugging Face or configured fallback."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.model_name = self.settings.hf_embedding_model
        self._st_model: Any = None
        self._hf_client: Any = None
        self._active_backend: str = "uninitialized"
        self._dimension: int = DEFAULT_DIMENSION
        self._status_detail: str = ""
        self._init_backend()

    def _init_backend(self) -> None:
        pref = self.settings.embedding_backend

        if pref in {"auto", "sentence_transformers"}:
            try:
                from sentence_transformers import SentenceTransformer  # type: ignore

                self._st_model = SentenceTransformer(self.model_name)
                dim = self._st_model.get_sentence_embedding_dimension()
                self._dimension = int(dim) if dim else DEFAULT_DIMENSION
                self._active_backend = "sentence_transformers"
                self._status_detail = f"Loaded local Hugging Face model {self.model_name}"
                return
            except Exception as exc:
                if pref == "sentence_transformers":
                    logger.warning("sentence_transformers requested but unavailable: %s", exc)

        if pref in {"auto", "hf_api"} and self.settings.hf_api_token:
            try:
                from huggingface_hub import InferenceClient

                self._hf_client = InferenceClient(
                    token=self.settings.hf_api_token,
                    timeout=self.settings.external_api_timeout_seconds,
                )
                self._active_backend = "hf_inference_api"
                self._status_detail = f"Configured Hugging Face Inference API ({self.model_name})"
                return
            except Exception as exc:
                logger.warning("Failed to initialize Hugging Face InferenceClient: %s", exc)

        self._active_backend = "local_hash_fallback"
        if not self.settings.hf_api_token:
            self._status_detail = (
                "HF_API_TOKEN not set and sentence-transformers not installed; "
                "using deterministic local hash embeddings so vector retrieval remains operational."
            )
        else:
            self._status_detail = "Using local deterministic hash fallback embeddings."

    @property
    def active_backend(self) -> str:
        return self._active_backend

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def status(self) -> dict[str, str | int]:
        return {
            "backend": self._active_backend,
            "model": self.model_name,
            "dimension": self._dimension,
            "detail": self._status_detail,
        }

    def _embed_hf_batches(self, text_list: list[str]) -> np.ndarray:
        """Call HF Inference API in bounded batches and pool/normalize outputs consistently."""
        batches: list[np.ndarray] = []
        for start in range(0, len(text_list), HF_BATCH_SIZE):
            batch = text_list[start : start + HF_BATCH_SIZE]
            raw = self._hf_client.feature_extraction(batch, model=self.model_name)
            arr = np.asarray(raw, dtype=np.float32)
            if arr.ndim == 3:
                arr = arr.mean(axis=1)
            elif arr.ndim == 1:
                arr = arr.reshape(1, -1)
            if arr.ndim != 2 or arr.shape[0] != len(batch) or arr.shape[1] == 0:
                raise ValueError(f"Unexpected HF embedding shape {arr.shape} for batch size {len(batch)}")
            batches.append(arr)
        combined = np.vstack(batches) if len(batches) > 1 else batches[0]
        self._dimension = int(combined.shape[1])
        return _normalize_rows(combined)

    def embed_texts(self, texts: Iterable[str], expected_dim: int | None = None) -> np.ndarray:
        """Encode a sequence of texts into an L2-normalized float32 NumPy matrix."""
        text_list = [str(t) for t in texts]
        target_dim = expected_dim or self._dimension
        if not text_list:
            return np.zeros((0, target_dim), dtype=np.float32)

        if self._active_backend == "sentence_transformers" and self._st_model is not None:
            vecs = self._st_model.encode(text_list, convert_to_numpy=True, show_progress_bar=False)
            arr = _normalize_rows(np.asarray(vecs, dtype=np.float32))
            if expected_dim is None or arr.shape[1] == expected_dim:
                return arr

        if self._active_backend == "hf_inference_api" and self._hf_client is not None:
            try:
                arr = self._embed_hf_batches(text_list)
                if expected_dim is None or arr.shape[1] == expected_dim:
                    return arr
                logger.warning(
                    "HF embedding dimension %d does not match expected index dimension %d; using fallback.",
                    arr.shape[1],
                    expected_dim,
                )
            except Exception as exc:
                logger.warning(
                    "HF Inference API embedding call failed (%s); falling back to local hash.",
                    type(exc).__name__,
                )

        return _deterministic_hash_embed(text_list, dim=target_dim)

    def embed_query(self, query: str, expected_dim: int | None = None) -> np.ndarray:
        """Encode a single search query into a shape-(1, dim) normalized float32 array."""
        return self.embed_texts([query], expected_dim=expected_dim)
