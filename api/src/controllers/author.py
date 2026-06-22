"""Author CRUD actions"""
from uuid import UUID
from fastapi import HTTPException
from src.models.connection import DBConnection
from src.models.author import AuthorCreate, AuthorUpdate

async def get_authors(conn: DBConnection):
    """Get all authors"""
    rows = await conn.fetch("SELECT * FROM Author;")
    return [dict(row) for row in rows]

async def get_author(author_id: UUID, conn: DBConnection):
    """Gets an author by id"""
    row = await conn.fetchrow("SELECT * FROM Author WHERE id_author = $1;", author_id)
    if not row:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return dict(row)

async def create_author(data: AuthorCreate, conn: DBConnection):
    """Creates an author"""
    query = "INSERT INTO Author (name, description) VALUES ($1, $2) RETURNING id_author;"
    author_id = await conn.fetchval(query, data.name, data.description)
    return {"id_author": str(author_id), "message": "Autor creado"}

async def update_author(author_id: UUID, data: AuthorUpdate, conn: DBConnection):
    """Updates one author"""
    query = """
        UPDATE Author 
        SET name = COALESCE($1, name),
            description = COALESCE($2, description)
        WHERE id_author = $3
        RETURNING id_author;
    """
    updated_id = await conn.fetchval(query, data.name, data.description, author_id)
    if not updated_id:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return {"message": "Autor actualizado"}

async def delete_author(author_id: UUID, conn: DBConnection):
    """Deletes an author"""
    query = """
        DELETE FROM Author 
        WHERE id_author = $1 
        RETURNING id_author;
    """
    deleted_id = await conn.fetchval(query, author_id)
    if not deleted_id:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    return {"message": "Autor eliminado"}
