"""Archivo main para todo"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db import lifespan
from config import get_config
from src.routes.auth import auth_router
from src.routes.author import author_router
from src.routes.album import album_router
from src.routes.playlist import playlist_router
from src.routes.songs import songs_router
from src.models.connection import DBConnection


app = FastAPI(lifespan=lifespan)
config = get_config()

# Add cors middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[config.ORIGIN, "http://localhost:4321"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(author_router)
app.include_router(album_router)
app.include_router(playlist_router)
app.include_router(songs_router)



@app.get("/health")
async def health(conn: DBConnection):
    """Get the system status"""
    try:
        row = await conn.fetchval("SELECT 1 = 1;")
        return {
            "status": "working",
            "ready": True,
            "db_working": row
        }
    except Exception as e:
        return {
            "status": "database not working",
            "ready": False,
            "deail": str(e)
        }
