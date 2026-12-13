from mysql.connector.aio import connect
from mysql.connector.aio.abstracts import MySQLConnectionAbstract

from src.core.config import (
    MYSQL_DATABASE,
    MYSQL_HOST,
    MYSQL_PASSWORD,
    MYSQL_PORT,
    MYSQL_USER,
)


async def create_connection() -> MySQLConnectionAbstract:
    conn = await connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DATABASE,
        autocommit=True,
        charset="utf8mb4",
    )
    assert isinstance(conn, MySQLConnectionAbstract)
    return conn


async def close_connection(conn: MySQLConnectionAbstract) -> None:
    await conn.close()
