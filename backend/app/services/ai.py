"""Provider-agnostic AI service.

All provider calls happen on the backend. Transient provider errors are retried
briefly. If no provider is configured (or it keeps failing), callers fall back
to the deterministic curriculum coach so the learning flow never breaks.
"""
from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass

import httpx

from ..config import settings

logger = logging.getLogger("ai_engineer_60.ai")


@dataclass
class AIResponse:
    text: str
    provider: str
    model: str
    fallback: bool = False
    error: str | None = None


def configured_provider() -> str:
    requested = (settings.ai_provider or "auto").lower()
    if requested == "gemini":
        return "gemini" if settings.gemini_api_key else "local"
    if requested in {"openai", "openai-compatible"}:
        return "openai" if settings.openai_api_key else "local"
    if requested == "local":
        return "local"
    if settings.gemini_api_key:
        return "gemini"
    if settings.openai_api_key:
        return "openai"
    return "local"


async def complete(
    system: str,
    messages: list[dict],
    *,
    json_mode: bool = False,
    temperature: float = 0.6,
    max_tokens: int = 1400,
) -> AIResponse:
    provider = configured_provider()
    if provider == "local":
        return AIResponse(text="", provider="local", model="curriculum-coach", fallback=True)
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            if provider == "gemini":
                return await _gemini(system, messages, json_mode, temperature, max_tokens)
            return await _openai(system, messages, json_mode, temperature, max_tokens)
        except Exception as exc:  # pragma: no cover - network dependent
            last_error = exc
            if attempt < 2:
                logger.warning("AI provider %s attempt %s failed: %s; retrying", provider, attempt + 1, exc)
                await asyncio.sleep(0.5 * (attempt + 1))
                continue
    logger.warning("AI provider %s failed: %s", provider, last_error)
    return AIResponse(
        text="",
        provider=provider,
        model="unknown",
        fallback=True,
        error="The AI provider is unavailable right now. I switched to the built-in curriculum coach.",
    )


async def _gemini(system: str, messages: list[dict], json_mode: bool, temperature: float, max_tokens: int) -> AIResponse:
    contents = []
    for message in messages:
        role = "model" if message.get("role") == "assistant" else "user"
        contents.append({"role": role, "parts": [{"text": str(message.get("content", ""))}]})
    payload = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
        ],
    }
    if json_mode:
        payload["generationConfig"]["responseMimeType"] = "application/json"
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/{settings.gemini_model}:generateContent"
    )
    async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
        response = await client.post(
            url,
            json=payload,
            headers={"x-goog-api-key": settings.gemini_api_key},
        )
        response.raise_for_status()
        data = response.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(part.get("text", "") for part in parts).strip()
    if not text:
        raise RuntimeError("Gemini returned an empty response")
    return AIResponse(text=text, provider="gemini", model=settings.gemini_model)


async def _openai(system: str, messages: list[dict], json_mode: bool, temperature: float, max_tokens: int) -> AIResponse:
    payload: dict = {
        "model": settings.openai_model,
        "messages": [{"role": "system", "content": system}, *messages],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    base = settings.openai_base_url.rstrip("/")
    async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
        response = await client.post(
            f"{base}/chat/completions",
            json=payload,
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
        )
        response.raise_for_status()
        data = response.json()
    text = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
    if not text:
        raise RuntimeError("The AI provider returned an empty response")
    return AIResponse(text=text.strip(), provider="openai", model=settings.openai_model)


def parse_json_object(text: str) -> dict | None:
    if not text:
        return None
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("```")[1]
        if cleaned.startswith("json"):
            cleaned = cleaned[4:]
    try:
        value = json.loads(cleaned)
        return value if isinstance(value, dict) else None
    except ValueError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start >= 0 and end > start:
            try:
                value = json.loads(cleaned[start : end + 1])
                return value if isinstance(value, dict) else None
            except ValueError:
                return None
    return None
