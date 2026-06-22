"""Youtube Links using pydantic"""
from pydantic import BaseModel

class YTLinks(BaseModel):
    """Links to get"""
    links: list[str]
