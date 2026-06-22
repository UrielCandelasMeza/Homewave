"""Album CRUD actions"""
from uuid import UUID
from fastapi import HTTPException
from src.models.connection import DBConnection
from src.models.album import AlbumCreate,AlbumUpdate


async def get_albums(conn: DBConnection):
    """Get all the albums"""
    rows = await conn.fetch("SELECT * FROM Album;")
    return [dict(row) for row in rows]

async def get_album(album_id: UUID, conn: DBConnection):
    """Get one album by id"""
    row = await conn.fetchrow("SELECT * FROM Album WHERE id_album = $1;", album_id)
    if not row:
        raise HTTPException(status_code=404, detail="Álbum no encontrado")
    return dict(row)

async def create_album(data: AlbumCreate, conn: DBConnection):
    """Creates new album"""
    query = """
        INSERT INTO Album (name, cover_route, description, release_date) 
        VALUES ($1, $2, $3, $4) 
        RETURNING id_album;
    """
    album_id = await conn.fetchval(
                query,
                data.name,
                data.cover_route,
                data.description,
                data.release_date)
    return {"id_album": str(album_id), "message": "Álbum creado"}

async def update_album(album_id: UUID, data: AlbumUpdate, conn: DBConnection):
    """Updates an album by id"""
    query = """
        UPDATE Album 
        SET name = COALESCE($1, name),
            cover_route = COALESCE($2, cover_route),
            description = COALESCE($3, description),
            release_date = COALESCE($4, release_date)
        WHERE id_album = $5
        RETURNING id_album;
    """
    updated_id = await conn.fetchval(
                query,
                data.name,
                data.cover_route,
                data.description,
                data.release_date,
                album_id)
    if not updated_id:
        raise HTTPException(status_code=404, detail="Álbum no encontrado")
    return {"message": "Álbum actualizado"}

async def delete_album(album_id: UUID, conn: DBConnection):
    """Deletes album by id"""
    query = """
        DELETE FROM Album 
        WHERE id_album = $1 
        RETURNING id_album;
    """
    deleted_id = await conn.fetchval(query, album_id)
    if not deleted_id:
        raise HTTPException(status_code=404, detail="Álbum no encontrado")
    return {"message": "Álbum eliminado"}
