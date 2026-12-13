import os

import mysql.connector
from mysql.connector import Error


def get_mysql_version(config: dict[str, str]) -> str:
    try:
        connection = mysql.connector.connect(**config)
        if connection.is_connected():
            version = connection.get_server_info()
            connection.close()
            return str(version)
    except Error as e:
        return str(e)
    return ""


if __name__ == "__main__":
    db_config = {"host": "localhost", "user": "root", "password": os.environ["MYSQL_PASSWORD"]}
    print(get_mysql_version(db_config))
