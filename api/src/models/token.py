"""Token model"""

from typing import Annotated
from fastapi import Cookie

Token = Annotated[str | None, Cookie()]
