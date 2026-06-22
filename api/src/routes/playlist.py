"""Actions for the playlist"""

from fastapi import APIRouter, Depends
from src.lib.validate_token import validate_token
from src.controllers.playlist import (
    create_new_playlist,
    update_playlist,
    delete_playlist,
    add_song_to_playlist,
    get_playlist_songs,
    reorder_song,
    get_playlist_info,
    get_all_playlists
)

playlist_router = APIRouter(
    prefix="/api/playlist",
    tags=["Playlist"],
    dependencies=[Depends(validate_token)]
)

# Create playlist
playlist_router.add_api_route("/create", create_new_playlist, methods=["POST"])

# Update playlist
playlist_router.add_api_route("/update/{playlist_id}", update_playlist, methods=["PUT"])

# Delte playlist
playlist_router.add_api_route("/delete/{playlist_id}", delete_playlist, methods=["DELETE"])

# Add song to a playlist
playlist_router.add_api_route("/add_song/{playlist_id}", add_song_to_playlist, methods=["POST"])

# Reorder playlist
playlist_router.add_api_route(
    "/reorder/{playlist_id}/songs/{song_id}",
    reorder_song,
    methods=["PUT"]
)

playlist_router.add_api_route("/get/{playlist_id}", get_playlist_songs, methods=["GET"])

playlist_router.add_api_route("/info/{playlist_id}", get_playlist_info, methods=["GET"])

playlist_router.add_api_route("/user", get_all_playlists, methods=["GET"])
