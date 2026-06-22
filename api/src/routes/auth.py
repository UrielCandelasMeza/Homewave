"""Defining the auth route for the user"""

from fastapi import APIRouter
from src.controllers.auth import login, register, verify_token

auth_router = APIRouter(
    prefix="/api/auth",
    tags=["Auth"]
)

auth_router.add_api_route("/register", register, methods=["POST"])
auth_router.add_api_route("/login", login, methods=["POST"])
auth_router.add_api_route("/verify", verify_token, methods=["GET"])

