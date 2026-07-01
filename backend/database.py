"""
database.py
Handles SQLite connection and initialization for TaskFlow.

To migrate to MySQL/PostgreSQL in production:
- Swap sqlite3 for mysql-connector-python / psycopg2
- Replace '?' placeholders with '%s'
- Update schema.sql types (AUTOINCREMENT -> AUTO_INCREMENT / SERIAL)
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "taskflow.db")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")


def get_db_connection():
    """Returns a new SQLite connection with row access by column name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Creates tables from schema.sql if they don't already exist."""
    conn = get_db_connection()
    with open(SCHEMA_PATH, "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print(f"Database initialized at {DB_PATH}")


if __name__ == "__main__":
    init_db()
