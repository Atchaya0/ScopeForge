import asyncio
import json
import os
import re
from pathlib import Path
from typing import Protocol, TypeVar

import httpx
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv(Path(__file__).resolve().parents[2] / ".env", interpolate=False)
Model = TypeVar("Model", bound=BaseModel)


class ProviderError(Exception):
    """A public-safe provider failure."""


class Provider(Protocol):
    async def structured(self, instruction: str, data: dict, schema: type[Model]) -> Model: ...


class HostedProvider:
    def __init__(self, provider: str, model: str, key: str):
        self.provider = provider
        self.model = model
        self.key = key

    async def structured(self, instruction: str, data: dict, schema: type[Model]) -> Model:
        payload = json.dumps(data, ensure_ascii=False)
        shape = schema.model_json_schema()
        if self.provider == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
            headers = {"x-goog-api-key": self.key}
            body = {
                "systemInstruction": {"parts": [{"text": instruction}]},
                "contents": [{"role": "user", "parts": [{"text": payload}]}],
                "generationConfig": {"responseMimeType": "application/json",
                                     "responseJsonSchema": shape, "maxOutputTokens": 10000},
            }
        else:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {"Authorization": f"Bearer {self.key}"}
            body = {
                "model": self.model,
                "messages": [{"role": "system", "content": instruction},
                             {"role": "user", "content": payload}],
                "response_format": {"type": "json_schema", "json_schema": {
                    "name": schema.__name__, "strict": True, "schema": shape}},
                "max_completion_tokens": 12000,
            }
        async with httpx.AsyncClient(timeout=httpx.Timeout(13, connect=4), trust_env=False) as client:
            for attempt in range(2):
                try:
                    reply = await client.post(url, json=body, headers=headers)
                    if reply.status_code in (400, 401, 403, 404, 422):
                        raise ProviderError("The AI provider rejected the configuration or request.")
                    reply.raise_for_status()
                    result = reply.json()
                    if self.provider == "gemini":
                        parts = result["candidates"][0]["content"]["parts"]
                        raw = "".join(part["text"] for part in parts if not part.get("thought"))
                    else:
                        raw = result["choices"][0]["message"]["content"]
                    return schema.model_validate_json(raw)
                except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
                    if attempt == 0:
                        await asyncio.sleep(0.4)
        raise ProviderError("The AI provider was unavailable or returned invalid results.")


def configured_provider() -> HostedProvider | None:
    provider = os.getenv("AI_PROVIDER", "groq").strip().lower()
    defaults = {"groq": "openai/gpt-oss-20b", "gemini": "gemini-3.5-flash-lite"}
    if provider not in defaults:
        return None
    model = os.getenv("AI_MODEL", "").strip() or defaults[provider]
    key = os.getenv(f"{provider.upper()}_API_KEY", "").strip()
    if not key or not re.fullmatch(r"[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)?", model):
        return None
    return HostedProvider(provider, model, key)
