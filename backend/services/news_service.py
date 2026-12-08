"""Travel news and disruption advisory service (GNews, NewsAPI, or Google News RSS)."""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote_plus

import requests

from config import Settings, get_settings

logger = logging.getLogger("travel_planner.news_service")


class NewsService:
    """Retrieves real travel news and disruption items without fabricating alerts."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def get_travel_news(self, location: str, max_items: int = 8) -> dict[str, Any]:
        """Fetch recent travel, weather disruption, or transport news for location."""
        fetched_at = datetime.now(timezone.utc).isoformat()
        if not location or not location.strip():
            return {
                "status": "unavailable",
                "location": location,
                "articles": [],
                "reason": "Location is required for news lookup.",
                "fetched_at": fetched_at,
            }

        query = f"{location.strip()} travel OR transport OR road closure OR weather advisory"

        # 1. GNews API (if configured)
        if self.settings.gnews_api_key:
            try:
                resp = requests.get(
                    "https://gnews.io/api/v4/search",
                    params={
                        "q": query,
                        "lang": "en",
                        "max": max_items,
                        "apikey": self.settings.gnews_api_key,
                    },
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    articles = [
                        {
                            "title": a.get("title", ""),
                            "summary": a.get("description", ""),
                            "source_name": (a.get("source") or {}).get("name", "GNews"),
                            "source_url": a.get("url", ""),
                            "published_at": a.get("publishedAt", ""),
                            "affected_location": location,
                        }
                        for a in (data.get("articles") or [])[:max_items]
                    ]
                    return {
                        "status": "available",
                        "is_verified_live": True,
                        "provider": "GNews",
                        "location": location,
                        "articles": articles,
                        "fetched_at": fetched_at,
                    }
            except requests.RequestException as exc:
                logger.info("GNews request failed: %s", type(exc).__name__)

        # 2. NewsAPI (if configured)
        if self.settings.newsapi_key:
            try:
                resp = requests.get(
                    "https://newsapi.org/v2/everything",
                    params={
                        "q": query,
                        "language": "en",
                        "sortBy": "publishedAt",
                        "pageSize": max_items,
                        "apiKey": self.settings.newsapi_key,
                    },
                    timeout=self.settings.external_api_timeout_seconds,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    articles = [
                        {
                            "title": a.get("title", ""),
                            "summary": a.get("description", ""),
                            "source_name": (a.get("source") or {}).get("name", "NewsAPI"),
                            "source_url": a.get("url", ""),
                            "published_at": a.get("publishedAt", ""),
                            "affected_location": location,
                        }
                        for a in (data.get("articles") or [])[:max_items]
                    ]
                    return {
                        "status": "available",
                        "is_verified_live": True,
                        "provider": "NewsAPI",
                        "location": location,
                        "articles": articles,
                        "fetched_at": fetched_at,
                    }
            except requests.RequestException as exc:
                logger.info("NewsAPI request failed: %s", type(exc).__name__)

        # 3. Google News RSS feed (public, no API key needed when online)
        rss_url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-IN&gl=IN&ceid=IN:en"
        try:
            resp = requests.get(rss_url, timeout=self.settings.external_api_timeout_seconds)
            if resp.status_code == 200 and resp.text.strip():
                root = ET.fromstring(resp.text)
                articles = []
                for item in root.findall("./channel/item")[:max_items]:
                    title = (item.findtext("title") or "").strip()
                    link = (item.findtext("link") or "").strip()
                    pub_date = (item.findtext("pubDate") or "").strip()
                    source_el = item.find("source")
                    source_name = source_el.text.strip() if source_el is not None and source_el.text else "Google News RSS"
                    if title:
                        articles.append(
                            {
                                "title": title,
                                "summary": title,
                                "source_name": source_name,
                                "source_url": link,
                                "published_at": pub_date,
                                "affected_location": location,
                            }
                        )
                return {
                    "status": "available",
                    "is_verified_live": True,
                    "provider": "Google News RSS",
                    "location": location,
                    "articles": articles,
                    "fetched_at": fetched_at,
                }
        except (requests.RequestException, ET.ParseError) as exc:
            logger.info("Google News RSS unavailable: %s", type(exc).__name__)

        return {
            "status": "unavailable",
            "is_verified_live": False,
            "provider": None,
            "location": location,
            "articles": [],
            "reason": (
                "Live news sources are currently unreachable or unconfigured. "
                "Configure GNEWS_API_KEY or NEWSAPI_KEY in backend/.env, or check outbound network connectivity."
            ),
            "missing_configuration": ["GNEWS_API_KEY", "NEWSAPI_KEY"],
            "fetched_at": fetched_at,
        }
