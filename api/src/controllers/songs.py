"""Functionality for the songs actions"""
import os
from uuid import UUID
from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from src.models.connection import DBConnection
from src.models.yt_urls import YTLinks
from src.lib.youtube_downloader import download
from src.lib.upload_files import process_uploaded_files

def parse_year(value) -> int | None:
    """Coerce a year value to a 4-digit int, handling YYYYMMDD strings from yt-dlp."""
    if not value:
        return None
    try:
        return int(str(value)[:4])
    except (ValueError, TypeError):
        return None

async def search_bar(
        search_param: str,
        conn: DBConnection):
    """Get the songs for name"""
    query = """
        SELECT entity_type, ARRAY_AGG(entity_id) AS ids
        FROM global_search($1)
        GROUP BY entity_type;
    """

    records = await conn.fetch(query, search_param)

    if not records:
        return {
            "songs": [],
            "authors": [],
            "playlists": [],
            "genres": []
        }
    results = {"Song": [], "Author": [], "Playlist": [], "Genre": []}

    # Format the records from the db into an dictionary
    results.update({
        record["entity_type"]: [str(uid) for uid in record["ids"]] for record in records
    })


    # Get songs
    query = "SELECT * FROM get_song_details($1);"

    song_records = await conn.fetch(query, results["Song"])


    # Get authors
    query = """
        SELECT id_author, name FROM Author 
        WHERE id_author = ANY($1);
    """

    author_records = await conn.fetch(query, results["Author"])

    # Get playlists
    query = """
        SELECT id_playlist, name from Playlist
        WHERE id_playlist = ANY($1);
    """

    playlist_records = await conn.fetch(query, results["Playlist"])

    # Get genres
    query = """
        SELECT id_genre, name FROM Genre
        WHERE id_genre = ANY($1);
    """

    genre_records = await conn.fetch(query, results["Genre"])

    songs = []
    authors = []
    playlists = []
    genres = []

    if song_records:
        songs = [dict(record) for record in song_records]

    if author_records:
        authors = [dict(record) for record in author_records]

    if playlist_records:
        playlists = [dict(record) for record in playlist_records]

    if genre_records:
        genres = [dict(record) for record in genre_records]

    return {
        "songs": songs,
        "authors": authors,
        "playlists": playlists,
        "genres": genres
    }

async def get_all_songs(conn: DBConnection):
    """Get all songs to display on the homepage"""
    query = """
        SELECT * FROM get_song_details(
            (SELECT COALESCE(ARRAY_AGG(id_song), '{}'::UUID[]) FROM Song)
        );
    """
    records = await conn.fetch(query)
    if not records:
        return []
    return [dict(record) for record in records]



async def detail_song(
        song_id: UUID,
        conn: DBConnection):
    """Get the plain data"""
    query = "SELECT * FROM get_songs_details($1);"

    # This returns an array dont forget
    song_record = await conn.fetch(query, song_id)

    if not song_record:
        raise HTTPException(status_code=404, detail="Cancion no encontrada")

    song = dict(song_record[0])

    return {"song": song}

async def play_song(song_id: UUID, conn: DBConnection):
    """Provides the auidio file based on the route"""

    query = """
        SELECT title, file_route FROM Song
        WHERE id_song = $1;
    """

    song_record = await conn.fetchrow(query, song_id)

    if not song_record:
        raise HTTPException(status_code=404, detail="Cancion no encontrada")

    song = dict(song_record)

    file_route = song["file_route"]

    if not os.path.exists(file_route):
        raise HTTPException(status_code=404, detail="Cancion no encontrada")

    query = "SELECT add_song_history($1);"
    await conn.execute(query, song_id)

    # Also update playbacks count
    await conn.execute("INSERT INTO Playbacks (id_song) VALUES ($1);", song_id)

    return FileResponse(
        path=file_route,
        media_type="audio/mpeg",
        filename=song["title"]
   )

async def get_cover(song_id: UUID, conn: DBConnection):
    """Provides the cover photo to the front"""

    query = """
        SELECT title, cover_route FROM Song
        WHERE id_song = $1;
    """

    song_record = await conn.fetchrow(query, song_id)

    if not song_record:
        raise HTTPException(status_code=404, detail="Cancion no encontrada")

    song = dict(song_record)
    cover_route = song["cover_route"]

    # No cover stored or file missing — return 204 so the frontend
    # onerror handler can show the placeholder without a noisy error.
    if not cover_route or not os.path.exists(cover_route):
        return Response(status_code=204)

    return FileResponse(
        path=cover_route,
        media_type="image/jpeg",
        filename=song["title"]
    )

async def add_song_youtube(links: YTLinks, conn: DBConnection):
    """Downloads the video and inserts into the bd"""

    results = []
    for url in links.links:
        results.extend(download(url))

    query = """
        SELECT insert_song_metadata(
            $1, $2, $3, $4, $5, $6, $7, $8
        );
    """

    id_results = []

    for metadata in results:
        song_id = await conn.fetchval(
            query,
            metadata["file"],
            metadata["title"],
            metadata["duration"],
            metadata["author"],
            metadata["album"],
            parse_year(metadata["year"]),
            metadata["genre"],
            metadata["cover"]
        )
        id_results.append(str(song_id))

    return {
        "songs": id_results,
        "procesed": len(id_results)
    }

async def add_song_file(files: list[UploadFile], conn: DBConnection):
    """Uploads music files into the server"""
    results = process_uploaded_files(files)

    query = """
        SELECT insert_song_metadata(
            $1, $2, $3, $4, $5, $6, $7, $8
        );
    """

    id_results = []

    for metadata in results:
        song_id = await conn.fetchval(
            query,
            metadata["file"],
            metadata["title"],
            metadata["duration"],
            metadata["author"],
            metadata["album"],
            parse_year(metadata["year"]),
            metadata["genre"],
            metadata["cover"]
        )
        id_results.append(str(song_id))

    return {
        "songs": id_results,
        "procesed": len(id_results)
    }

async def update_song_details(
    song_id: UUID,
    title: str | None,
    song_year: int | None,
    authors: list[UUID] | None,
    albums: list[UUID] | None,
    genres: list[UUID] | None,
    conn: DBConnection
):
    """Updates a song's details and associations"""
    
    if title or song_year is not None:
        await conn.execute(
            """
            UPDATE Song 
            SET title = COALESCE($1, title),
                song_year = COALESCE($2, song_year)
            WHERE id_song = $3
            """,
            title, song_year, song_id
        )

    # Update authors
    if authors is not None:
        await conn.execute("DELETE FROM Song_Author WHERE id_song = $1", song_id)
        for auth_id in authors:
            await conn.execute("INSERT INTO Song_Author(id_song, id_author) VALUES ($1, $2)", song_id, auth_id)

    # Update albums
    if albums is not None:
        await conn.execute("DELETE FROM Album_Song WHERE id_song = $1", song_id)
        for alb_id in albums:
            await conn.execute("INSERT INTO Album_Song(id_album, id_song) VALUES ($1, $2)", alb_id, song_id)

    # Update genres
    if genres is not None:
        await conn.execute("DELETE FROM Song_Genre WHERE id_song = $1", song_id)
        for gen_id in genres:
            await conn.execute("INSERT INTO Song_Genre(id_song, id_genre) VALUES ($1, $2)", song_id, gen_id)

    return {"message": "Canción actualizada exitosamente"}
