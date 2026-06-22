"""Defining the db connection model"""
from typing import Annotated
from fastapi import Depends
from asyncpg import Connection
from db import get_db_connection

DBConnection = Annotated[Connection,Depends(get_db_connection)]
