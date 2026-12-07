from fastapi import FastAPI

from app.config import settings
from app.core.middleware import RequestTimingMiddleware
from app.repositories.memory import MemoryStore
from app.routers import authors, books, health


def create_app(store: MemoryStore | None = None) -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="BookNest catalog API. Try the examples in each endpoint's schema.",
    )
    application.state.store = store or MemoryStore()
    application.add_middleware(RequestTimingMiddleware)
    application.include_router(health.router)
    application.include_router(books.router, prefix="/api/v1")
    application.include_router(authors.router, prefix="/api/v1")
    return application


app = create_app()
