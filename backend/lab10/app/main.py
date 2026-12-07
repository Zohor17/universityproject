from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.middleware import RequestTimingMiddleware
from app.config import settings
from app.routers import authors, auth, books, health, loans, profiles


def create_app() -> FastAPI:
    application = FastAPI(
        title="BookNest Catalog API",
        version="2.0.0",
        description="PostgreSQL-backed catalog, authors and library loans.",
    )
    application.add_middleware(RequestTimingMiddleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
    )
    application.include_router(health.router)
    application.include_router(auth.router, prefix="/api/v1")
    application.include_router(profiles.router, prefix="/api/v1")
    application.include_router(books.router, prefix="/api/v1")
    application.include_router(authors.router, prefix="/api/v1")
    application.include_router(loans.router, prefix="/api/v1")
    return application


app = create_app()
