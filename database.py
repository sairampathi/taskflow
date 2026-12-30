import os

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    connection = psycopg2.connect(database_url)
    return connection


def get_cursor(connection):
    return connection.cursor(cursor_factory=RealDictCursor)


def init_db():
    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGSERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id BIGSERIAL PRIMARY KEY,
                title TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT FALSE,
                user_id BIGINT NOT NULL REFERENCES users(id)
            )
        """)

        connection.commit()

    except psycopg2.Error:
        connection.rollback()
        raise

    finally:
        connection.close()
