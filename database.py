import sqlite3


def init_db(conn):
    conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        department TEXT NOT NULL,
        full_name TEXT NOT NULL,
        created_at TEXT NOT NULL
        )
    """)
    conn.commit()

def get_connection(path="MyApp.db"):
    conn = sqlite3.connect(path)
    init_db(conn)
    return conn
    