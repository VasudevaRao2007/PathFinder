"""News Impact Agent for travel disruptions and safety advisories (never fabricates news)."""

from __future__ import annotations

import json
from typing import Any

from agents.base_agent import BaseAgent
from ai.groq_client import GroqClient
from ai.rag_pipeline import RAGPipeline
from services.news_service import NewsService

DISRUPTION_KEYWORDS = {
    "closure": "road_closure",
    "closed": "road_closure",
    "blocked": "road_closure",
    "strike": "strike",
    "bandh": "strike",
    "protest": "strike",
    "cancelled": "transport_disruption",
    "delay": "transport_disruption",
    "flood": "natural_disaster",
    "landslide": "natural_disaster",
    "cyclone": "natural_disaster",
    "earthquake": "natural_disaster",
    "advisory": "public_safety_advisory",
    "restriction": "local_restriction",
    "curfew": "local_restriction",
    "festival": "public_event",
}


class NewsImpactAgent(BaseAgent):
    """Analyzes verified external travel news without ever fabricating alerts."""

    name = "NewsImpactAgent"

    def __init__(
        self,
        groq_client: GroqClient,
        rag_pipeline: RAGPipeline,
        news_service: NewsService,
    ) -> None:
        super().__init__(groq_client, rag_pipeline)
        self.news_service = news_service

    def run(self, preferences: dict[str, Any], destination: str) -> dict[str, Any]:
        news_res = self.news_service.get_travel_news(location=destination, max_items=8)
        articles = news_res.get("articles", [])

        alerts: list[dict[str, Any]] = []
        for art in articles:
            text_blob = f"{art.get('title', '')} {art.get('summary', '')}".lower()
            matched_cat = "general_travel_news"
            severity = "info"
            for kw, cat in DISRUPTION_KEYWORDS.items():
                if kw in text_blob:
                    matched_cat = cat
                    if cat in {"road_closure", "strike", "natural_disaster", "local_restriction"}:
                        severity = "warning"
                    break
            alerts.append(
                {
                    "category": matched_cat,
                    "severity": severity,
                    "affected_location": art.get("affected_location", destination),
                    "title": art.get("title", ""),
                    "summary": art.get("summary", ""),
                    "source_name": art.get("source_name", ""),
                    "source_url": art.get("source_url", ""),
                    "published_at": art.get("published_at", ""),
                }
            )

        llm_output = None
        llm_error = None
        if articles:
            llm_output, llm_error = self._run_llm_reasoning(
                system_prompt=(
                    "You are a News Impact Agent. Summarize ONLY the retrieved real news items below. "
                    "Never invent incidents, closures, or alerts. Return JSON with key 'impact_summary' "
                    "and 'precautions' (list of strings)."
                ),
                user_prompt=json.dumps(
                    {"destination": destination, "retrieved_articles": alerts}, ensure_ascii=False
                ),
                required_keys=["impact_summary"],
            )

        return {
            "agent": self.name,
            "status": news_res.get("status", "unavailable"),
            "destination": destination,
            "is_verified_live": news_res.get("is_verified_live", False),
            "provider": news_res.get("provider"),
            "missing_configuration": news_res.get("missing_configuration", []),
            "reason": news_res.get("reason"),
            "news_items": articles,
            "alerts": alerts,
            "impact_summary": (
                llm_output.get("impact_summary")
                if llm_output
                else (
                    f"Retrieved {len(articles)} live news items for {destination}."
                    if articles
                    else "No live news items available (offline or unconfigured news API); no alerts fabricated."
                )
            ),
            "precautions": llm_output.get("precautions", []) if llm_output else [],
            "llm_enhanced": llm_output is not None,
            "llm_error": llm_error,
        }
