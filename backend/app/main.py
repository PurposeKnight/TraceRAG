"""
FastAPI application entry point.
Configures the app, middleware, and lifecycle events.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api import routes
from app.utils.logger import logger


def create_app() -> FastAPI:
    """
    Application factory for the FastAPI app.
    Configures CORS, routes, and lifecycle events.
    """
    app = FastAPI(
        title=settings.API_TITLE,
        version=settings.API_VERSION,
        description="Production-grade RAG (Retrieval-Augmented Generation) Pipeline API",
        debug=settings.DEBUG,
    )

    # CORS middleware — permissive for local dev, restrict in production
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # TODO: Restrict to frontend URL in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(routes.router)

    @app.on_event("startup")
    async def startup_event():
        """Initialize services on application startup."""
        logger.info("=" * 60)
        logger.info(f"  {settings.API_TITLE} v{settings.API_VERSION}")
        logger.info(f"  LLM Provider: {settings.LLM_PROVIDER}")
        logger.info(f"  LLM Model: {settings.OPENAI_MODEL}")
        logger.info(f"  Embedding Model: {settings.EMBEDDING_MODEL}")
        logger.info(f"  MongoDB: {settings.MONGODB_URI[:30]}...")
        logger.info("=" * 60)
        logger.info("RAG Pipeline API is ready!")

    @app.on_event("shutdown")
    async def shutdown_event():
        """Cleanup on application shutdown."""
        from app.core.mongodb_client import mongodb_client
        mongodb_client.close()
        logger.info("RAG Pipeline API shut down.")

    return app


# Create the app instance
app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )
