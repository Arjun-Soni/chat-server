"""Chat server application factory."""

from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

from chat_server.config import settings
from chat_server.logger import setup_logging, logger
from chat_server.database.connection import init_db, close_db
from chat_server.services.room_manager import room_manager
from chat_server.handlers import websocket


setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("Starting application", version=settings.app_version)
    await init_db()
    yield
    logger.info("Shutting down application")
    await close_db()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(websocket.router)


@app.get("/")
async def index() -> FileResponse:
    """Serve the web client."""
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return FileResponse(os.path.join(base_dir, "static", "index.html"))


@app.get("/api/rooms")
async def get_rooms() -> dict:
    """Get list of active rooms and their member counts."""
    rooms = room_manager.get_all_rooms()
    return {
        "rooms": [
            {"name": name, "members": count}
            for name, count in rooms.items()
        ],
        "total_rooms": len(rooms),
    }


@app.get("/api/rooms/{room_name}")
async def get_room(room_name: str) -> dict:
    """Get room information and connected users."""
    size = room_manager.get_room_size(room_name)
    return {
        "room_name": room_name,
        "members": size,
        "status": "active" if size > 0 else "empty",
    }


@app.get("/api/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.app_version,
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception) -> JSONResponse:
    """Global exception handler."""
    logger.error("Unhandled exception", error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "chat_server.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
