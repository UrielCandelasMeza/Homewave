"""Create the pool for postgresql bd"""

from contextlib import asynccontextmanager
import asyncpg
from fastapi import FastAPI, Request
from config import get_config

config = get_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage the connection pool lifespan"""
    app.state.pool = await asyncpg.create_pool(config.DATABASE_URL)
    yield

    await app.state.pool.close()

async def get_db_connection(request: Request):
    """Get the db connection without using this everytime"""
    async with request.app.state.pool.acquire() as conn:
        yield conn
