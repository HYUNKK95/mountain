"""FastAPI entry point (plan.md §1-2 Presentation layer)."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import (
    routes_admin,
    routes_character,
    routes_info,
    routes_save,
    routes_session,
    routes_turn,
)
from .db.base import Base
from .db.session import get_engine
from .settings import get_settings
from .utils.logging import configure_logging, get_logger

logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    logger.info("startup", provider=settings.llm_provider)
    # 개발 간편화: DB 없을 경우 스키마 자동 생성
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()
    logger.info("shutdown")


def create_app() -> FastAPI:
    app = FastAPI(
        title="wuxia-engine",
        version="0.1.0",
        description="정통 무협 인터랙티브 스토리 엔진",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    api_prefix = "/api/v1"
    app.include_router(routes_session.router, prefix=api_prefix)
    app.include_router(routes_character.router, prefix=api_prefix)
    app.include_router(routes_turn.router, prefix=api_prefix)
    app.include_router(routes_save.router, prefix=api_prefix)
    app.include_router(routes_info.router, prefix=api_prefix)
    app.include_router(routes_admin.router, prefix=api_prefix)

    @app.get("/")
    async def root() -> dict:
        return {"service": "wuxia-engine", "status": "ok"}

    @app.get("/healthz")
    async def healthz() -> dict:
        return {"ok": True}

    return app


app = create_app()


def run() -> None:  # pragma: no cover — uvicorn entry
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "wuxia_engine.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False,
    )


if __name__ == "__main__":  # pragma: no cover
    run()
