from typing import Annotated

from fastapi import Depends, Request
from mysql.connector.aio.abstracts import MySQLConnectionAbstract

from src.infra.db import FilesRepository, UsersRepository


def get_conn(request: Request) -> MySQLConnectionAbstract:
    conn: MySQLConnectionAbstract = request.app.state.conn
    return conn


ConnDep = Annotated[MySQLConnectionAbstract, Depends(get_conn)]


def get_users_repo(conn: ConnDep) -> UsersRepository:
    return UsersRepository(conn)


def get_files_repo(conn: ConnDep) -> FilesRepository:
    return FilesRepository(conn)


UsersRepoDep = Annotated[UsersRepository, Depends(get_users_repo)]
FilesRepoDep = Annotated[FilesRepository, Depends(get_files_repo)]
