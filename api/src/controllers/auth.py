"""User Controller"""
from fastapi import HTTPException, Response, Depends
from asyncpg import UniqueViolationError
from src.models.user import User
from src.models.connection import DBConnection
from src.lib.hash import hash_text, text_match
from src.lib.jwt import generate_token, send_cookie
from src.lib.validate_token import validate_token

async def register(user: User, conn: DBConnection):
    """Register process"""
    if not user:
        return {"success": False, "message": "El usuario el requerido"}

    try:
        query = """
            SELECT * FROM "User"
            WHERE username = $1;
        """
        user_found = await conn.fetchrow(query, user.username)

        if user_found:
            raise HTTPException(status_code=400, detail="El nombre de usuario ya esta registrado")

        hashed_password = hash_text(user.password)

        query = """
            INSERT INTO "User" (username, password)
            VALUES ($1, $2)
            RETURNING id_user;
        """

        hashed_string = hashed_password.decode('utf-8')

        new_id = await conn.fetchval(query, user.username, hashed_string)
        return {"success": True, "message": "Registro exitoso", "id": new_id}
    except UniqueViolationError as ex:
        print(ex)
        raise HTTPException(status_code=400, detail="El registro esta repetido")

async def login(
        user: User,
        response: Response,
        conn: DBConnection):
    """Login process"""
    if not user:
        return {"success": False, "message": "El usuario es requerido"}

    try:
        query = """
            SELECT * FROM "User"
            WHERE username = $1; 
        """
        user_found = await conn.fetchrow(query, user.username)

        if not user_found:
            raise HTTPException(status_code=400, detail="El nombre de usuario no existe")

        user_found = dict(user_found)
        hashed_password = user_found["password"]

        print(hashed_password)
        password_match = text_match(user.password, hashed_password)
        
        if not password_match:
            raise HTTPException(status_code=400, detail="Las contraseñas no existen")

        token = generate_token(user_found["id_user"])

        send_cookie(token, response)

        return {
            "success": True,
            "user": {
                "id": user_found["id_user"],
                "username": user_found["username"]
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Error interno del servidor")

async def verify_token(
        user: dict = Depends(validate_token)
    ):
    """Verifies user session status and returns user data if active"""
    return {
        "success": True,
        "user": user
    }
