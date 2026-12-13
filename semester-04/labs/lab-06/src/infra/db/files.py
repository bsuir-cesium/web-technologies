from typing import Any

from mysql.connector.aio.abstracts import MySQLConnectionAbstract

from src.infra.db.models import FileMeta


class FilesRepository:
    def __init__(self, conn: MySQLConnectionAbstract) -> None:
        self._conn = conn

    async def create(
        self,
        *,
        owner_id: int,
        original_name: str,
        stored_name: str,
        content_type: str,
        size: int,
    ) -> FileMeta:
        async with await self._conn.cursor() as cur:
            await cur.execute(
                "INSERT INTO files "
                "(owner_id, original_name, stored_name, content_type, size) "
                "VALUES (%s, %s, %s, %s, %s)",
                (owner_id, original_name, stored_name, content_type, size),
            )
            file_id = cur.lastrowid
            await cur.execute(_SELECT_FILE + " WHERE id = %s", (file_id,))
            row = await cur.fetchone()
        assert row is not None
        return _row_to_file(row)

    async def get_by_id(self, file_id: int) -> FileMeta | None:
        async with await self._conn.cursor() as cur:
            await cur.execute(_SELECT_FILE + " WHERE id = %s", (file_id,))
            row = await cur.fetchone()
        return _row_to_file(row) if row else None

    async def list_by_owner(self, owner_id: int) -> list[FileMeta]:
        async with await self._conn.cursor() as cur:
            await cur.execute(
                _SELECT_FILE + " WHERE owner_id = %s ORDER BY uploaded_at DESC, id DESC",
                (owner_id,),
            )
            rows = await cur.fetchall()
        return [_row_to_file(row) for row in rows]

    async def delete(self, file_id: int, owner_id: int) -> bool:
        async with await self._conn.cursor() as cur:
            await cur.execute(
                "DELETE FROM files WHERE id = %s AND owner_id = %s",
                (file_id, owner_id),
            )
            return bool(cur.rowcount and cur.rowcount > 0)


_SELECT_FILE = (
    "SELECT id, owner_id, original_name, stored_name, content_type, size, uploaded_at FROM files"
)


def _row_to_file(row: tuple[Any, ...]) -> FileMeta:
    return FileMeta(
        id=int(row[0]),
        owner_id=int(row[1]),
        original_name=str(row[2]),
        stored_name=str(row[3]),
        content_type=str(row[4]),
        size=int(row[5]),
        uploaded_at=row[6],
    )
