import asyncio
import logging
import os
from collections import deque
from time import monotonic

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .providers import configured_provider
from .schemas import AnalyseRequest, Analysis
from .service import analyse

log = logging.getLogger("briefready")


class RequestGuard:
    def __init__(self, app, limit: int):
        self.app = app
        self.limit = limit
        self.hits = {}
        self.global_hits = deque()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] != "/analyse" or scope["method"] != "POST":
            return await self.app(scope, receive, send)
        now = monotonic()
        self.hits = {ip: times for ip, times in self.hits.items() if times[-1] > now - 60}
        ip = (scope.get("client") or ("unknown",))[0]
        times = self.hits.get(ip, deque())
        for bucket in (times, self.global_hits):
            while bucket and bucket[0] <= now - 60:
                bucket.popleft()
        if len(times) >= self.limit or len(self.global_hits) >= self.limit * 8:
            return await JSONResponse({"detail": "Too many requests. Try again in a minute."},
                                      429, headers={"Retry-After": "60"})(scope, receive, send)
        self.hits[ip] = times
        times.append(now)
        self.global_hits.append(now)
        headers = dict(scope["headers"])
        if headers.get(b"content-type", b"").split(b";")[0].strip().lower() != b"application/json":
            return await JSONResponse({"detail": "Send the request as JSON."}, 415)(scope, receive, send)
        body = bytearray()
        deadline = monotonic() + 8
        try:
            while True:
                message = await asyncio.wait_for(receive(), timeout=deadline - monotonic())
                if message["type"] == "http.disconnect":
                    return
                body.extend(message["body"])
                if len(body) > 74000:
                    return await JSONResponse({"detail": "The request body is too large."}, 413)(scope, receive, send)
                if not message.get("more_body"):
                    break
        except asyncio.TimeoutError:
            return await JSONResponse({"detail": "Request upload timed out."}, 408)(scope, receive, send)

        async def replay():
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)


def create_app(rate_limit: int = 10) -> FastAPI:
    api = FastAPI(title="BriefReady", version="1.0.0")
    slots = asyncio.Semaphore(6)
    api.add_middleware(RequestGuard, limit=rate_limit)
    origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    # Optional: this project's own Vercel deployment URLs, e.g. ^https://scopeforgebridge(-[a-z0-9-]+)?\.vercel\.app$
    pattern = os.getenv("CORS_ORIGIN_REGEX", "").strip()
    if pattern and not (pattern.startswith("^https://") and pattern.endswith("$") and ".*" not in pattern):
        pattern = ""  # refuse open-ended patterns
    api.add_middleware(CORSMiddleware, allow_origins=[o.strip().rstrip("/") for o in origins if o.strip() not in ("", "*")],
                       allow_origin_regex=pattern or None,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

    @api.exception_handler(RequestValidationError)
    async def validation_error(_request: Request, _error: RequestValidationError):
        return JSONResponse({"detail": "Enter 1–6,000 characters and accept the privacy notice."}, 422)

    @api.get("/health")
    async def health():
        provider = configured_provider()
        configured_models = []
        if provider:
            for item in getattr(provider, "providers", [provider]):
                configured_models.append(f"{item.provider}:{item.model}")
                if item.fallback:
                    configured_models.append(f"{item.provider}:{item.fallback}")
        return {"status": "ok", "provider": provider.provider if provider else None,
                "models": configured_models,
                "version": os.getenv("RENDER_GIT_COMMIT", "local")[:7]}

    @api.post("/analyse", response_model=Analysis)
    async def analyse_request(request: AnalyseRequest, provider=Depends(configured_provider)):
        if slots.locked():
            return JSONResponse({"detail": "The analysis queue is full. Please retry shortly."}, 503)
        async with slots:
            try:
                result = await analyse(request.text, provider)
            except Exception as error:  # Keep the error inside CORS so the browser can read it.
                log.error("analyse failed: %s", type(error).__name__)  # never log request text
                return JSONResponse({"detail": "BriefReady hit an unexpected server error. Please retry.",
                                     "kind": "server"}, 500, headers={"Cache-Control": "no-store"})
        return JSONResponse(result.model_dump(), headers={"Cache-Control": "no-store"})

    return api


app = create_app()
