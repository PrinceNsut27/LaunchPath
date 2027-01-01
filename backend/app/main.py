"""FastAPI application entrypoint for LaunchPath."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.exceptions import register_exception_handlers
from app.routers import (
    ai_coach,
    auth,
    canvas,
    discovery,
    financials,
    gtm,
    health,
    incubation,
    market,
    mvp,
    ventures,
)


def create_app() -> FastAPI:
    """Construct and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.2.0",
        description="Guided, evidence-first venture-building workspace for student founders.",
        debug=settings.debug,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    prefix = settings.api_v1_prefix
    app.include_router(health.router, prefix=prefix)
    app.include_router(auth.router, prefix=prefix)
    app.include_router(ventures.router, prefix=prefix)
    app.include_router(discovery.router, prefix=prefix)
    app.include_router(market.router, prefix=prefix)
    app.include_router(canvas.router, prefix=prefix)
    app.include_router(mvp.router, prefix=prefix)
    app.include_router(gtm.router, prefix=prefix)
    app.include_router(financials.router, prefix=prefix)
    app.include_router(incubation.router, prefix=prefix)
    app.include_router(ai_coach.router, prefix=prefix)

    return app


app = create_app()
