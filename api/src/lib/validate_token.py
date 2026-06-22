"""Middleware / Dependency for validating JWT tokens and user session"""
from fastapi import Request, HTTPException
import jwt
from config import get_config
from src.models.token import Token
from src.models.connection import DBConnection

config = get_config()

async def validate_token(
    request: Request,
    conn: DBConnection,
    auth_token: Token = None

):
    """
    Validates the 'auth_token' cookie.
    If valid, checks if the user exists in the DB (active session verification),
    stores user data in request.state.user, and returns it.
    """
    if not auth_token:
        print("No token")
        raise HTTPException(
            status_code=401,
            detail="No autorizado: No se encontró un token de sesión."
        )

    try:
        # Decode the token
        payload = jwt.decode(auth_token, config.JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="No autorizado: Token inválido."
            )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="No autorizado: El token de sesión ha expirado."
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="No autorizado: Token de sesión inválido."
        )

    # Verify if the user exists in the database (active session verification)
    query = """
        SELECT id_user, username 
        FROM "User"
        WHERE id_user = $1;
    """
    user_found = await conn.fetchrow(query, user_id)
    if not user_found:
        raise HTTPException(
            status_code=401,
            detail="No autorizado: El usuario asociado a la sesión no existe."
        )

    # Save user info to request.state so it's accessible in other parts of the application
    user_dict = dict(user_found)
    request.state.user = user_dict
    return user_dict
