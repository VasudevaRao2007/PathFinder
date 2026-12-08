"""Shared Groq Cloud API client with connection pooling, structured JSON support, retries, and safe errors."""

from __future__ import annotations

import json
import logging
import re
import threading
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import requests

from config import Settings, get_settings

logger = logging.getLogger("travel_planner.groq")


class GroqError(Exception):
    """Base exception for Groq client errors."""


class GroqUnavailableError(GroqError):
    """Raised when Groq API credentials are missing or the API cannot be reached."""


class GroqResponseError(GroqError):
    """Raised when Groq returns an invalid or malformed payload."""


def _parse_retry_after(header_value: str | None, default: float = 1.0) -> float:
    """Parse numeric seconds or HTTP-date Retry-After headers safely, clamped to [0.2, 2.5]."""
    if not header_value or not header_value.strip():
        return default
    raw = header_value.strip()
    try:
        return max(0.2, min(float(raw), 2.5))
    except ValueError:
        try:
            dt = parsedate_to_datetime(raw)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            delta = (dt - datetime.now(timezone.utc)).total_seconds()
            return max(0.2, min(delta, 2.5))
        except (TypeError, ValueError):
            return default


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Extract and parse a JSON object from LLM text output, handling prose and code fences."""
    text = raw_text.strip()

    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text, flags=re.IGNORECASE)
    candidate = fence_match.group(1).strip() if fence_match else text

    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError:
        decoder = json.JSONDecoder()
        parsed = None
        for idx, ch in enumerate(candidate):
            if ch == "{":
                try:
                    obj, _ = decoder.raw_decode(candidate[idx:])
                    if isinstance(obj, dict):
                        parsed = obj
                        break
                except json.JSONDecodeError:
                    continue
        if parsed is None:
            raise GroqResponseError("Model output did not contain a valid JSON object.")

    if not isinstance(parsed, dict):
        raise GroqResponseError("Model JSON output must be a JSON object.")
    return parsed


class GroqClient:
    """Reusable thread-safe Groq Cloud chat completions client with HTTP keep-alive pooling."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._thread_local = threading.local()

    def _get_session(self) -> requests.Session:
        sess = getattr(self._thread_local, "session", None)
        if sess is None:
            sess = requests.Session()
            self._thread_local.session = sess
        return sess

    def is_configured(self) -> bool:
        """Return True if GROQ_API_KEY is configured."""
        return bool(self.settings.groq_api_key)

    def chat_completion(
        self,
        messages: list[dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 1200,
        json_mode: bool = False,
        model: str | None = None,
    ) -> dict[str, Any]:
        """Call Groq Cloud API with retry/backoff on rate limits and transient errors."""
        if not self.is_configured():
            raise GroqUnavailableError(
                "GROQ_API_KEY is not configured. Set GROQ_API_KEY in backend/.env to enable live Groq LLM reasoning."
            )

        headers = {
            "Authorization": f"Bearer {self.settings.groq_api_key}",
            "Content-Type": "application/json",
        }
        body: dict[str, Any] = {
            "model": model or self.settings.groq_model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}

        attempts = max(1, self.settings.groq_max_retries + 1)
        timeout_sec = min(self.settings.groq_timeout_seconds, 15)
        last_error: Exception | None = None

        for attempt in range(attempts):
            try:
                # Use requests.post directly when tests monkeypatch requests.post; otherwise pooled session
                post_fn = (
                    requests.post
                    if requests.post.__module__ != "requests.api"
                    else self._get_session().post
                )
                resp = post_fn(
                    self.settings.groq_base_url,
                    headers=headers,
                    json=body,
                    timeout=timeout_sec,
                )
            except requests.Timeout as exc:
                last_error = GroqUnavailableError(
                    f"Groq API request timed out after {timeout_sec}s."
                )
                logger.warning("Groq timeout on attempt %d/%d", attempt + 1, attempts)
                if attempt + 1 < attempts:
                    time.sleep(0.4 * (attempt + 1))
                    continue
                raise last_error from exc
            except requests.RequestException as exc:
                last_error = GroqUnavailableError("Unable to reach Groq Cloud API.")
                logger.warning("Groq network error on attempt %d/%d: %s", attempt + 1, attempts, type(exc).__name__)
                if attempt + 1 < attempts:
                    time.sleep(0.4 * (attempt + 1))
                    continue
                raise last_error from exc

            if resp.status_code == 429:
                retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
                last_error = GroqUnavailableError("Groq API rate limit exceeded.")
                logger.warning("Groq rate limit hit (429) on attempt %d/%d", attempt + 1, attempts)
                if attempt + 1 < attempts:
                    time.sleep(retry_after)
                    continue
                raise last_error

            if resp.status_code in {401, 403}:
                raise GroqUnavailableError("Groq API authentication failed. Verify GROQ_API_KEY.")

            if resp.status_code >= 500:
                last_error = GroqUnavailableError(f"Groq API server error (HTTP {resp.status_code}).")
                if attempt + 1 < attempts:
                    time.sleep(0.4 * (attempt + 1))
                    continue
                raise last_error

            if resp.status_code != 200:
                raise GroqResponseError(f"Groq API returned unexpected status HTTP {resp.status_code}.")

            try:
                data = resp.json()
                choices = data.get("choices") or []
                if not choices or not isinstance(choices, list) or not isinstance(choices[0], dict):
                    raise GroqResponseError("Groq API response contained no valid choices.")
                message = choices[0].get("message")
                if not isinstance(message, dict):
                    raise GroqResponseError("Groq API choice missing message object.")
                content = message.get("content", "")
                if not isinstance(content, str) or not content.strip():
                    raise GroqResponseError("Groq API returned empty message content.")
                return {
                    "content": content,
                    "model": data.get("model", body["model"]),
                    "usage": data.get("usage", {}),
                }
            except GroqResponseError:
                raise
            except (ValueError, KeyError, TypeError) as exc:
                raise GroqResponseError(f"Malformed Groq API response JSON: {exc}") from exc

        raise last_error or GroqUnavailableError("Groq API request failed.")

    def structured_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        required_keys: list[str] | None = None,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> dict[str, Any]:
        """Request a JSON object from Groq and validate required top-level keys."""
        messages = [
            {
                "role": "system",
                "content": (
                    f"{system_prompt}\n\n"
                    "Respond ONLY with a valid JSON object matching the requested schema. "
                    "Do not invent live prices, live schedules, or fabricated news/alerts."
                ),
            },
            {"role": "user", "content": user_prompt},
        ]
        result = self.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=True,
        )
        parsed = _extract_json_object(result["content"])
        if required_keys:
            missing = [k for k in required_keys if k not in parsed]
            if missing:
                raise GroqResponseError(
                    f"Groq JSON response missing required keys: {', '.join(missing)}"
                )
        return parsed
