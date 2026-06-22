"""Add song, play song and get the cover file"""

from fastapi import APIRouter, Depends
from src.lib.validate_token import validate_token
from src.controllers.songs import (
    search_bar,
    play_song,
    detail_song,
    get_cover,
    add_song_file,
    add_song_youtube,
    get_all_songs,
    update_song_details
)
from src.models.song import SongUpdate

songs_router = APIRouter(
    prefix="/api/songs",
    tags=["Songs"],
    dependencies=[Depends(validate_token)]
)

# Get all songs
songs_router.add_api_route("/all", get_all_songs, methods=["GET"])

# Seach bar
songs_router.add_api_route("/get/{search_param}", search_bar, methods=["GET"])

# Get audio file
songs_router.add_api_route("/stream/song/{song_id}", play_song, methods=["GET"])

# Get cover file
songs_router.add_api_route("/stream/cover/{song_id}", get_cover, methods=["GET"])

# Get detail song
songs_router.add_api_route("/get/{song_id}", detail_song, methods=["GET"])

# Add song/playlist from yt
songs_router.add_api_route("/add/youtube", add_song_youtube, methods=["POST"])

# Add some file/files from the device
songs_router.add_api_route("/add/device", add_song_file, methods=["POST"])

# Update song metadata
@songs_router.put("/update/{song_id}")
async def update_song(song_id: str, data: SongUpdate, conn=Depends(validate_token)):
    # Import UUID locally or use str
    from uuid import UUID
    return await update_song_details(
        song_id=UUID(song_id),
        title=data.title,
        song_year=data.song_year,
        authors=[UUID(a) for a in data.authors] if data.authors else None,
        albums=[UUID(a) for a in data.albums] if data.albums else None,
        genres=[UUID(g) for g in data.genres] if data.genres else None,
        conn=conn
    )
