"""Model used for body in http fetch"""
from pydantic import BaseModel

class User(BaseModel):
    """Class user extends BaseModel"""
    id: str | None = None
    username: str
    password: str

