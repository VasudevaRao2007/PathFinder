"""Base class for specialized AI travel agents sharing Groq LLM and FAISS RAG access."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from ai.groq_client import GroqClient, GroqError
from ai.rag_pipeline import RAGPipeline

logger = logging.getLogger("travel_planner.agents")


def infer_season_from_date(iso_date: str) -> str:
    """Map an ISO date (YYYY-MM-DD) to an Indian travel season label."""
    try:
        month = datetime.strptime(iso_date[:10], "%Y-%m-%d").month
    except ValueError:
        return "unknown"
    if month in {11, 12, 1, 2}:
        return "winter"
    if month in {3, 4, 5}:
        return "summer"
    if month in {6, 7, 8, 9}:
        return "monsoon"
    return "post-monsoon"


class BaseAgent:
    """Shared foundation providing RAG retrieval and validated Groq structured reasoning."""

    name: str = "BaseAgent"

    def __init__(self, groq_client: GroqClient, rag_pipeline: RAGPipeline) -> None:
        self.groq = groq_client
        self.rag = rag_pipeline

    def _retrieve_context(
        self, query: str, city: str | None = None, category: str | None = None, top_k: int = 5
    ) -> dict[str, Any]:
        return self.rag.retrieve(query=query, top_k=top_k, city=city, category=category)

    def _run_llm_reasoning(
        self,
        system_prompt: str,
        user_prompt: str,
        required_keys: list[str] | None = None,
    ) -> tuple[dict[str, Any] | None, str | None]:
        """Execute Groq structured completion and capture availability/validation errors cleanly."""
        if not self.groq.is_configured():
            return None, "GROQ_API_KEY not configured; returning grounded dataset/service output."
        try:
            result = self.groq.structured_completion(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=required_keys,
            )
            return result, None
        except GroqError as exc:
            logger.warning("%s LLM reasoning degraded: %s", self.name, exc)
            return None, str(exc)
