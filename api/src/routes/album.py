"""Album CRUD routes"""

from fastapi import APIRouter, Depends
from src.lib.validate_token import validate_token
from src.controllers.album import (
    get_albums,
    get_album,
    create_album,
    update_album,
    delete_album
)

album_router = APIRouter(
    prefix="/api/album",
    tags=["Album"],
    dependencies=[Depends(validate_token)]
)

# Gets all the albums
album_router.add_api_route("/get", get_albums, methods=["GET"])

# Gets one album
album_router.add_api_route("/get/{album_id}", get_album, methods=["GET"])

# Creates one album
album_router.add_api_route("/create", create_album, methods=["POST"])

# Updates one album
album_router.add_api_route("/update/{album_id}", update_album, methods=["PUT"])

# Deletes an album
album_router.add_api_route("/delete/{album_id}", delete_album, methods=["DELETE"])
