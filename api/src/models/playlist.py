"""Create Playlist Model"""

from pydantic import BaseModel

class CreatePlaylist(BaseModel):
    """Name required, description optional"""
    name: str
    description: str | None = None

class UpdatePlaylist(CreatePlaylist):
    """All is optional"""
    name: str | None = None
    is_favorite: bool | None = None

