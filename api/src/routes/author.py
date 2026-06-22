"""Author routes"""

from fastapi import APIRouter, Depends
from src.lib.validate_token import validate_token
from src.controllers.author import (
    get_authors,
    get_author,
    create_author,
    update_author,
    delete_author
)

author_router = APIRouter(
    prefix="/api/author",
    tags=["Author"],
    dependencies=[Depends(validate_token)]
)

# Gets all the authors
author_router.add_api_route("/get", get_authors, methods=["GET"])

# Gets one author
author_router.add_api_route("/get/{author_id}", get_author, methods=["GET"])

# Creates one author
author_router.add_api_route("/create", create_author, methods=["POST"])

# Updates one author
author_router.add_api_route("/update/{author_id}", update_author, methods=["PUT"])

# Deletes an author
author_router.add_api_route("/delete/{author_id}", delete_author, methods=["DELETE"])
