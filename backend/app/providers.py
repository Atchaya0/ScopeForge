import asyncio
import json
import os
import re
from contextvars import ContextVar
from pathlib import Path
from typing import Protocol, TypeVar

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv(Path(__file__).resolve().parents[2] / ".env", interpolate=False)
Model = TypeVar("Model", bound=BaseModel)
provider_trace: ContextVar[list[dict[str, str]] | None] = ContextVar("provider_trace", default=None)


class ProviderError(Exception):
    """A public-safe provider failure."""


class RateLimited(Exception):
    """The provider returned HTTP 429 for the requested model."""


def provider_schema(value):
    """Retain server validation while avoiding expensive provider grammar bounds."""
    if isinstance(value, dict):
        return {key: provider_schema(child) for key, child in value.items()
                if key not in {"minLength", "maxLength", "minItems", "maxItems", "title"}}
    if isinstance(value, list):
        return [provider_schema(child) for child in value]
    return value


class Provider(Protocol):
    async def structured(self, instruction: str, data: dict, schema: type[Model]) -> Model: ...


def transient_rejection(reply: httpx.Response) -> bool:
    """Groq reports sporadic strict-schema generation failures as HTTP 400."""
    if reply.status_code != 400:
        return False
    try:
        error = reply.json().get("error", {})
    except ValueError:
        return False
    text = f"{error.get('code', '')} {error.get('message', '')}".casefold()
    return "json_validate_failed" in text or "failed to generate" in text or "output_parse_failed" in text


class HostedProvider:
    def __init__(self, provider: str, model: str, key: str, fallback: str = ""):
        self.provider = provider
        self.model = model
        self.key = key
        self.fallback = fallback

    async def structured(self, instruction: str, data: dict, schema: type[Model]) -> Model:
        try:
            return await self._structured(self.model, instruction, data, schema)
        except RateLimited:
            if not self.fallback:
                raise ProviderError("The AI provider's rate limit was reached. Retry later.")
            try:
                return await self._structured(self.fallback, instruction, data, schema)
            except RateLimited:
                raise ProviderError("The AI provider's rate limit was reached. Retry later.")

    async def _structured(self, model: str, instruction: str, data: dict, schema: type[Model]) -> Model:
        payload = json.dumps(data, ensure_ascii=False)
        shape = provider_schema(schema.model_json_schema())
        if self.provider == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            headers = {"x-goog-api-key": self.key}
            body = {
                "systemInstruction": {"parts": [{"text": instruction}]},
                "contents": [{"role": "user", "parts": [{"text": payload}]}],
                "generationConfig": {"responseMimeType": "application/json",
                                     "responseJsonSchema": shape, "maxOutputTokens": 6000},
            }
        else:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.key}"}
            body = {
                "model": model,
                "messages": [{"role": "system", "content": instruction},
                             {"role": "user", "content": payload}],
                "response_format": {"type": "json_schema", "json_schema": {
                    "name": schema.__name__, "strict": True, "schema": shape}},
                "max_completion_tokens": 6000,
            }
            if model.startswith("openai/gpt-oss"):
                body["reasoning_effort"] = "medium" if model == "openai/gpt-oss-120b" else "low"
        async with httpx.AsyncClient(timeout=httpx.Timeout(13, connect=4), trust_env=False) as client:
            failure = "The AI provider was unavailable or returned invalid results."
            limited = False
            for attempt in range(3):
                try:
                    reply = await client.post(url, json=body, headers=headers)
                    if transient_rejection(reply):
                        await asyncio.sleep(0.4)
                        continue
                    if reply.status_code in (400, 401, 403, 404, 422):
                        raise ProviderError(f"The AI provider rejected the configuration or request (HTTP {reply.status_code}).")
                    if reply.status_code == 429:
                        limited = True
                        if self.fallback and model == self.model:
                            raise RateLimited()
                        wait = reply.headers.get("retry-after", "")
                        if attempt == 0 and wait.isdigit() and int(wait) <= 6:
                            await asyncio.sleep(int(wait) + 0.5)
                            continue
                        raise RateLimited()
                    reply.raise_for_status()
                    result = reply.json()
                    if self.provider == "gemini":
                        parts = result["candidates"][0]["content"]["parts"]
                        raw = "".join(part["text"] for part in parts if not part.get("thought"))
                    else:
                        raw = result["choices"][0]["message"]["content"]
                    parsed = schema.model_validate_json(raw)
                    trace = provider_trace.get()
                    if trace is not None:
                        trace.append({"provider": self.provider, "model": model, "schema": schema.__name__})
                    return parsed
                except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
                    if attempt < 2:
                        await asyncio.sleep(0.4)
        if limited:
            raise RateLimited()
        raise ProviderError(failure)


class ChainProvider:
    """Try independent providers in order; each response is still validated by the server."""

    def __init__(self, providers: list[HostedProvider]):
        self.providers = providers
        self.provider = providers[0].provider
        self.model = providers[0].model
        self.fallback = ", ".join(f"{p.provider}:{p.model}" for p in providers[1:])

    async def structured(self, instruction: str, data: dict, schema: type[Model]) -> Model:
        error = ProviderError("The AI provider was unavailable or returned invalid results.")
        for provider in self.providers:
            try:
                # Reserve time for each independent provider within the analysis-stage deadline.
                timeout = 12 if provider is not self.providers[-1] else 13
                return await asyncio.wait_for(provider.structured(instruction, data, schema), timeout)
            except asyncio.TimeoutError:
                error = ProviderError("The AI provider timed out.")
            except ProviderError as failure:
                error = failure
        raise error


def build_provider(provider: str, model: str, fallback: str = "") -> HostedProvider | None:
    defaults = {"groq": "openai/gpt-oss-20b", "gemini": "gemini-3.5-flash-lite"}
    if provider not in defaults:
        return None
    model = model or defaults[provider]
    key = os.getenv(f"{provider.upper()}_API_KEY", "").strip()
    pattern = r"[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)?"
    if not key or not re.fullmatch(pattern, model) or (fallback and not re.fullmatch(pattern, fallback)):
        return None
    return HostedProvider(provider, model, key, fallback if fallback != model else "")


def configured_provider() -> HostedProvider | ChainProvider | None:
    primary = build_provider(os.getenv("AI_PROVIDER", "groq").strip().lower(),
                             os.getenv("AI_MODEL", "").strip(), os.getenv("AI_FALLBACK_MODEL", "").strip())
    backup_name = os.getenv("AI_BACKUP_PROVIDER", "").strip().lower()
    backup = build_provider(backup_name, os.getenv("AI_BACKUP_MODEL", "").strip()) if backup_name else None
    chain = [item for item in (primary, backup) if item]
    if not chain:
        return None
    return chain[0] if len(chain) == 1 else ChainProvider(chain)
