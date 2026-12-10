import sqlite3


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            TEXT PRIMARY KEY,
            username      TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role          TEXT NOT NULL,
            department    TEXT NOT NULL,
            full_name     TEXT NOT NULL,
            created_at    TEXT NOT NULL
        )
    """)
    conn.commit()


def get_connection(path="warehouse.db"):
    conn = sqlite3.connect(path)
    init_db(conn)
    return conn


def insert_user(conn, user_id, username, password_hash, role, department, full_name, created_at):
    conn.execute(
        """
        INSERT INTO users (id, username, password_hash, role, department, full_name, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, username, password_hash, role, department, full_name, created_at),
    )
    conn.commit()


def get_user_by_id(conn, user_id):
    cursor = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    return cursor.fetchone()


def update_user(conn, user_id, full_name, department):
    cursor = conn.execute(
        "UPDATE users SET full_name = ?, department = ? WHERE id = ?",
        (full_name, department, user_id),
    )
    conn.commit()
    return cursor.rowcount


def delete_user(conn, user_id):
    cursor = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    return cursor.rowcount
    