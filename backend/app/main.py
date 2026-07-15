from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api.routes import analysis, auth, companies, health
from backend.app.core.config import settings
from backend.app.core.rate_limit import SlidingWindowRateLimiter


public_limiter = SlidingWindowRateLimiter(settings.public_rate_limit_per_hour)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Claim-level greenwashing audit API for corporate sustainability reports.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000", "http://localhost:3001"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def rate_limit(request: Request, call_next):
        if request.url.path.startswith("/health"):
            return await call_next(request)
        client = request.client.host if request.client else "unknown"
        if not public_limiter.allow(client):
            return JSONResponse({"detail": "Rate limit exceeded."}, status_code=429)
        return await call_next(request)

    app.include_router(health.router)
    app.include_router(analysis.router, prefix="/api")
    app.include_router(companies.router, prefix="/api")
    app.include_router(auth.router, prefix="/api")
    return app


app = create_app()

