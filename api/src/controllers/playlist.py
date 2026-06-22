"""Contollers for playlist actions"""
from uuid import UUID
from fastapi import HTTPException
from asyncpg import UniqueViolationError
from src.models.playlist import CreatePlaylist, UpdatePlaylist
from src.models.connection import DBConnection

async def create_new_playlist(data: CreatePlaylist, conn: DBConnection):
    """Creates new playlist"""
    query = """
        INSERT INTO Playlist (name, description) 
        VALUES ($1, $2) 
        RETURNING id_playlist;
    """
    try:
        playlist_id = await conn.fetchval(query, data.name, data.description)
        return {
            "id_playlist": str(playlist_id), 
            "message": "Playlist creada exitosamente"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def update_playlist(playlist_id: UUID, data: UpdatePlaylist, conn: DBConnection):
    """Modify the playlist"""
    query = """
        UPDATE Playlist 
        SET name = COALESCE($1, name),
            description = COALESCE($2, description),
            is_favorite = COALESCE($3, is_favorite)
        WHERE id_playlist = $4
        RETURNING id_playlist;
    """
    updated_id = await conn.fetchval(
        query,
        data.name,
        data.description,
        data.is_favorite,
        playlist_id
    )

    if not updated_id:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    return {"message": "Playlist actualizada"}

async def delete_playlist(playlist_id: UUID, conn: DBConnection):
    """Delete playlist"""
    query = "DELETE FROM Playlist WHERE id_playlist = $1 RETURNING id_playlist;"
    deleted_id = await conn.fetchval(query, playlist_id)

    if not deleted_id:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")

    return {"message": "Playlist eliminada"}

async def add_song_to_playlist(playlist_id: UUID, song_id: UUID, conn: DBConnection):
    """Add song to an existen playlist"""
    query = """
        INSERT INTO Playlist_Song (id_playlist, id_song, sort_order)
        VALUES (
            $1, 
            $2, 
            COALESCE((SELECT MAX(sort_order) FROM Playlist_Song WHERE id_playlist = $1), 0) + 1
        )
    """
    try:
        await conn.execute(query, playlist_id, song_id)
        # Actualiza el contador de la playlist
        query = """
            UPDATE Playlist 
            SET song_count = song_count + 1 
            WHERE id_playlist = $1;
        """
        await conn.execute(query, playlist_id)
        return {"message": "Canción añadida al final de la playlist"}
    except UniqueViolationError:
        raise HTTPException(status_code=400, detail="La canción ya está en la playlist")


# @router.patch("/{playlist_id}/songs/{song_id}/reorder")
async def reorder_song(playlist_id: UUID, song_id: UUID, new_order: int, conn: DBConnection):
    """Reorders the playlist to a better order"""
    if new_order < 1:
        raise HTTPException(status_code=400, detail="El orden debe ser mayor a 0")

    await conn.execute(
        "SELECT reorder_playlist_song($1, $2, $3)", 
        playlist_id,
        song_id,
        new_order
    )
    return {"message": "Orden actualizado"}

async def get_playlist_songs(playlist_id: UUID, conn: DBConnection):
    """Gets all the playlist songs"""
    query = "SELECT * FROM get_playlist_songs($1);"
    rows = await conn.fetch(query, playlist_id)

    return [dict(row) for row in rows]

async def get_playlist_info(playlist_id: UUID, conn: DBConnection):
    """Gets the playlist metadata"""
    query = "SELECT id_playlist, name, description, is_favorite, song_count FROM Playlist WHERE id_playlist = $1;"
    row = await conn.fetchrow(query, playlist_id)
    if not row:
        raise HTTPException(status_code=404, detail="Playlist no encontrada")
    return dict(row)

async def get_all_playlists(conn: DBConnection):
    """Gets all playlists"""
    query = "SELECT id_playlist, name, description, is_favorite, song_count FROM Playlist ORDER BY created_at DESC;"
    rows = await conn.fetch(query)
    return [dict(row) for row in rows]
