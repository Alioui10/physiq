"""Vision models, tried in order: the free open-source one first, then OpenAI.

Both speak the OpenAI protocol, so switching model is only configuration.
"""
import logging
from dataclasses import dataclass, field
from functools import lru_cache

from fastapi import HTTPException
from openai import APIError, AsyncOpenAI

from app.config import get_settings
from app.services.openai_client import get_openai_client

logger = logging.getLogger("physiq.vision")


@dataclass(frozen=True)
class VisionProvider:
    name: str
    client: AsyncOpenAI
    model: str
    extra: dict = field(default_factory=dict)


@lru_cache
def get_vision_providers() -> tuple[VisionProvider, ...]:
    s = get_settings()
    providers = []
    if s.vision_api_key:
        extra = {"reasoning_effort": s.vision_reasoning_effort} if s.vision_reasoning_effort else {}
        client = AsyncOpenAI(api_key=s.vision_api_key, base_url=s.vision_base_url, max_retries=0, timeout=40)
        providers.append(VisionProvider("open", client, s.vision_model, extra))
    if s.openai_api_key not in ("", "demo"):
        providers.append(VisionProvider("openai", get_openai_client(), s.openai_model))
    return tuple(providers)


async def complete_json(messages: list[dict], max_tokens: int) -> str:
    """Raw answer of the first provider that works (free quota used up → next one)."""
    for provider in get_vision_providers():
        try:
            response = await provider.client.chat.completions.create(
                model=provider.model,
                max_tokens=max_tokens,
                temperature=0,
                response_format={"type": "json_object"},
                messages=messages,
                extra_body=provider.extra or None,
            )
            logger.info("analysis answered by %s (%s)", provider.name, provider.model)
            return response.choices[0].message.content or ""
        except APIError as exc:
            logger.warning("vision provider %s failed: %s", provider.name, type(exc).__name__)
    raise HTTPException(status_code=503, detail="vision_unavailable")
