import os

import mysql.connector
from mysql.connector import Error

db_config = {
    "host": "localhost",
    "user": "root",
    "password": os.environ["MYSQL_PASSWORD"],
    "database": "test_db",
}

try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    create_table_query = """
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(50) NOT NULL,
        age INT,
        email VARCHAR(100)
    )
    """
    cursor.execute(create_table_query)
    print("Таблица 'users' успешно создана!")

    insert_data_query = """
    INSERT INTO users (name, age, email)
    VALUES
        ('Иван Иванов', 25, 'ivan@example.com'),
        ('Анна Смирнова', 28, 'anna@example.com'),
        ('Петр Петров', 32, 'petr@example.com')
    """
    cursor.execute(insert_data_query)

    conn.commit()
    print("Тестовые данные успешно добавлены!")

except Error as e:
    print("Произошла ошибка:", e)
finally:
    if "conn" in locals() and conn.is_connected():
        cursor.close()
        conn.close()
