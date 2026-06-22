"""Song Models"""
from typing import List, Optional
from pydantic import BaseModel

class SongUpdate(BaseModel):
    title: Optional[str] = None
    song_year: Optional[int] = None
    authors: Optional[List[str]] = None
    albums: Optional[List[str]] = None
    genres: Optional[List[str]] = None
