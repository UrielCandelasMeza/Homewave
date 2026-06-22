"""Album Models"""
from datetime import date
from pydantic import BaseModel


class AlbumCreate(BaseModel):
    """name required, else optional"""
    name: str
    cover_route: str | None = None
    description: str | None = None
    release_date: date | None = None

class AlbumUpdate(AlbumCreate):
    """name optional"""
    name: str | None = None
