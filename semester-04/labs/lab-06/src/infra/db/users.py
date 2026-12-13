from typing import Any

from mysql.connector.aio.abstracts import MySQLConnectionAbstract

from src.infra.db.models import User


class UsersRepository:
    def __init__(self, conn: MySQLConnectionAbstract) -> None:
        self._conn = conn

    async def create(self, username: str, password_hash: bytes) -> User:
        async with await self._conn.cursor() as cur:
            await cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, password_hash),
            )
            user_id = cur.lastrowid
            await cur.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE id = %s",
                (user_id,),
            )
            row = await cur.fetchone()
        assert row is not None
        return _row_to_user(row)

    async def get_by_username(self, username: str) -> User | None:
        async with await self._conn.cursor() as cur:
            await cur.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE username = %s",
                (username,),
            )
            row = await cur.fetchone()
        return _row_to_user(row) if row else None

    async def get_by_id(self, user_id: int) -> User | None:
        async with await self._conn.cursor() as cur:
            await cur.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE id = %s",
                (user_id,),
            )
            row = await cur.fetchone()
        return _row_to_user(row) if row else None


def _row_to_user(row: tuple[Any, ...]) -> User:
    return User(
        id=int(row[0]),
        username=str(row[1]),
        password_hash=bytes(row[2]),
        created_at=row[3],
    )
