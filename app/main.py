from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.routes import router

# from app.core.database import initialize_database
from app.core.db import engine
from app.core.logger import logger
from app.mcp.connection import mcp_manager
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting AgentWick API...")

    # initialize_database()
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    logger.info("Neon Postgres connection established.")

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

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Database health check failed.")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "database": "unavailable"},
        )

    return {
        "status": "healthy",
        "application": "AgentWick",
        "database": "connected",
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

# uvicorn app.main:app --reload
# {
#   "session_id": "session_id_001",
#   "message": "This is a first message"
# }
