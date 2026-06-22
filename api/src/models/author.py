"""Author models"""

from pydantic import BaseModel

class AuthorCreate(BaseModel):
    """name required, description optional"""
    name: str
    description: str | None = None

class AuthorUpdate(AuthorCreate):
    """All optional"""
    name: str | None = None
