"""Has all the functions for manage the jwt"""
from uuid import UUID
from datetime import datetime, timedelta, timezone
from fastapi import Request, Response, HTTPException
import jwt
from config import get_config

config = get_config()

def generate_token(user_id: UUID):
    """Generates all the token using user id"""
    payload = {
        "user_id": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=config.JWT_EXPIRES),
        "iat": datetime.now(timezone.utc)
    }
    token = jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")

    return token

def send_cookie(token: str, response: Response):
    """Send a cookie to the astro frontend"""
        
    response.set_cookie(
        key="auth_token",
        value=token,
        httponly=True,
        secure=config.JWT_COOKIE_SECURE,
        samesite=config.JWT_COOKIE_SAMESITE,
    )
    return response

def decode_token(token: str):
    """Decodes token into payload"""
    decoded_payload = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
    return decoded_payload

