from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.errors import register_error_handlers
from .api.routers import health, items
from .infrastructure.auth.keycloak import KeycloakTokenVerifier
from .infrastructure.config import Settings, get_settings
from .infrastructure.db.engine import create_engine, create_session_factory


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
        # Adapters partagés pour toute la durée de vie du process.
        engine = create_engine(settings.database_url)
        app.state.session_factory = create_session_factory(engine)
        app.state.token_verifier = KeycloakTokenVerifier(
            jwks_url=settings.keycloak_jwks_url,
            issuer=settings.keycloak_issuer,
            audience=settings.keycloak_audience,
        )
        yield
        await engine.dispose()

    app = FastAPI(
        title=settings.app_name,
        lifespan=lifespan,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(health.router, prefix="/api")
    app.include_router(items.router, prefix="/api")
    return app


app = create_app()
