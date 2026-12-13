from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.core.database import initialize_database
from app.core.logger import logger
from app.mcp.connection import mcp_manager


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting AgentWick API...")

    initialize_database()

    await mcp_manager.connect()

    logger.info("AgentWick MCP connection established.")

    yield

    logger.info("Shutting down AgentWick API...")

    await mcp_manager.disconnect()


app = FastAPI(
    title="AgentWick",
    description="An AI agent powered by LLM tool calling and MCP.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": "AgentWick",
    }


@app.get("/")
async def root():
    return {
        "service": "AgentWick",
        "status": "running",
        "health": "/health",
        "documentation": "/docs",
        "tools": "/api/v1/tools",
        "chat": "/api/v1/chat",
    }


app.include_router(
    router,
    prefix="/api/v1",
    tags=["Agent"],
)
