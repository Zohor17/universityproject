from fastapi import FastAPI

from app.core.middleware import RequestTimingMiddleware
from app.routers import authors, books, health, loans


def create_app() -> FastAPI:
    application = FastAPI(
        title="BookNest Catalog API",
        version="2.0.0",
        description="PostgreSQL-backed catalog, authors and library loans.",
    )
    application.add_middleware(RequestTimingMiddleware)
    application.include_router(health.router)
    application.include_router(books.router, prefix="/api/v1")
    application.include_router(authors.router, prefix="/api/v1")
    application.include_router(loans.router, prefix="/api/v1")
    return application


app = create_app()
