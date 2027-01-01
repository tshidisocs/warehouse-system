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

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id         TEXT PRIMARY KEY,
            token      TEXT UNIQUE NOT NULL,
            user_id    TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS batches (
            id         TEXT PRIMARY KEY,
            barcode    TEXT UNIQUE NOT NULL,
            client_id  TEXT NOT NULL,
            product_id TEXT NOT NULL,
            model      TEXT NOT NULL,
            quantity   INTEGER NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (created_by) REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS stock_requests (
            id               TEXT PRIMARY KEY,
            client_id        TEXT NOT NULL,
            product_id       TEXT NOT NULL,
            model            TEXT NOT NULL,
            quantity         INTEGER NOT NULL,
            status           TEXT NOT NULL
                             CHECK (status IN ('PENDING', 'APPROVED', 'COMPLETED', 'REJECTED')),
            created_by       TEXT NOT NULL,
            created_at       TEXT NOT NULL,
            updated_at       TEXT NOT NULL,
            approved_by      TEXT,
            completed_by     TEXT,
            rejected_by      TEXT,
            rejection_reason TEXT,
            FOREIGN KEY (created_by)   REFERENCES users(id),
            FOREIGN KEY (approved_by)  REFERENCES users(id),
            FOREIGN KEY (completed_by) REFERENCES users(id),
            FOREIGN KEY (rejected_by)  REFERENCES users(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS serial_numbers (
            serial               TEXT PRIMARY KEY,
            client_id            TEXT NOT NULL,
            product_id           TEXT NOT NULL,
            model                TEXT NOT NULL,
            status               TEXT NOT NULL
                                 CHECK (status IN ('AVAILABLE', 'ALLOCATED', 'SHIPPED')),
            batch_id             TEXT NOT NULL,
            allocated_to_request TEXT,
            created_at           TEXT NOT NULL,
            FOREIGN KEY (batch_id)             REFERENCES batches(id),
            FOREIGN KEY (allocated_to_request) REFERENCES stock_requests(id)
        )
    """)

    conn.commit()


def get_connection(path="warehouse.db"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    init_db(conn)
    return conn


# ---------- users ----------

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

def get_user_by_username(conn, username):
    cursor = conn.execute(
        "SELECT * FROM users WHERE username = ?",
        (username,)
    )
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


# ---------- sessions ----------

def insert_session(conn, session_id, token, user_id, expires_at):
    conn.execute(
        "INSERT INTO sessions (id, token, user_id, expires_at) VALUES (?, ?, ?, ?)",
        (session_id, token, user_id, expires_at),
    )
    conn.commit()


def get_session_by_token(conn, token):
    cursor = conn.execute("SELECT * FROM sessions WHERE token = ?", (token,))
    return cursor.fetchone()


def delete_session(conn, token):
    cursor = conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    return cursor.rowcount


# ---------- batches ----------

def insert_batch(conn, batch_id, barcode, client_id, product_id, model, quantity, created_by, created_at):
    conn.execute(
        """
        INSERT INTO batches (id, barcode, client_id, product_id, model, quantity, created_by, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (batch_id, barcode, client_id, product_id, model, quantity, created_by, created_at),
    )
    


def get_batch_by_barcode(conn, barcode):
    cursor = conn.execute("SELECT * FROM batches WHERE barcode = ?", (barcode,))
    return cursor.fetchone()


# ---------- serial numbers ----------

def insert_serial_number(conn, serial, client_id, product_id, model, status, batch_id, created_at):
    conn.execute(
        """
        INSERT INTO serial_numbers (serial, client_id, product_id, model, status, batch_id, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (serial, client_id, product_id, model, status, batch_id, created_at),
    )
    


def get_serial_number(conn, serial):
    cursor = conn.execute(
        "SELECT * FROM serial_numbers WHERE serial = ?",
        (serial,)
    )
    return cursor.fetchone()

def count_available_serials(conn, client_id, product_id, model,):
    cursor = conn.execute(
        """SELECT COUNT (*) FROM serial_numbers WHERE client_id = ? AND product_id = ? AND model = ? AND status = ?""",
    (client_id, product_id, model, "AVAILABLE")
    )
    return cursor.fetchone()[0]

def get_available_serials(conn, client_id, product_id, model):
    cursor = conn.execute(
        """SELECT * FROM serial_numbers WHERE client_id = ? AND product_id = ? AND model = ? AND status = ?""",
    (client_id, product_id, model, "AVAILABLE",)
    )
    return cursor.fetchall()

def allocate_serial(conn, serial, request_id):
    cursor = conn.execute(
        """UPDATE serial_numbers SET status = 'ALLOCATED', allocated_to_request = ? WHERE serial = ? AND status = 'AVAILABLE' """,
        (request_id, serial),
    )
    return cursor.rowcount

def update_serial_number_status(conn, serial, status):
    cursor = conn.execute(
        "UPDATE serial_numbers SET status = ? WHERE serial = ?",
        (status, serial),
    )
    conn.commit()
    return cursor.rowcount


def delete_serial_number(conn, serial):
    cursor = conn.execute("DELETE FROM serial_numbers WHERE serial = ?", (serial,))
    conn.commit()
    return cursor.rowcount


# ---------- stock requests ----------

def insert_stock_request(conn, request_id, client_id, product_id, model, quantity, status, created_by, created_at, updated_at):
    conn.execute(
        """
        INSERT INTO stock_requests (id, client_id, product_id, model, quantity, status, created_by, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (request_id, client_id, product_id, model, quantity, status, created_by, created_at, updated_at),
    )


def get_stock_request(conn, request_id):
    cursor = conn.execute("SELECT * FROM stock_requests WHERE id = ?", (request_id,))
    return cursor.fetchone()

def get_all_stock_requests(conn):
    cursor = conn.execute("SELECT * FROM stock_requests ORDER BY created_at DESC")
    return cursor.fetchall()

def get_all_users(conn):
    cursor = conn.execute(
        "SELECT id, username, role, department, full_name, created_at FROM users ORDER BY username ASC"
    )
    return cursor.fetchall()

def approve_stock_request(conn, request_id, approved_by, updated_at):
    cursor = conn.execute(
        """
        UPDATE stock_requests SET status = 'APPROVED', approved_by = ?, updated_at = ? WHERE id = ? AND status = 'PENDING'
        """,
        (approved_by, updated_at, request_id),
    )
    return cursor.rowcount


def complete_stock_request(conn, request_id, completed_by, updated_at):
    cursor = conn.execute(
        """UPDATE stock_requests SET status = 'COMPLETED', completed_by = ?, updated_at = ? WHERE id = ? AND status = 'APPROVED'
        """,
        (completed_by, updated_at, request_id),
    )
    return cursor.rowcount


def reject_stock_request(conn, request_id, rejected_by, rejection_reason, updated_at):
    cursor = conn.execute(
        """
        UPDATE stock_requests
        SET status = 'REJECTED', rejected_by = ?, rejection_reason = ?, updated_at = ?
        WHERE id = ? AND status = 'APPROVED'
        """,
        (rejected_by, rejection_reason, updated_at, request_id),
    )
    return cursor.rowcount


def delete_stock_request(conn, request_id):
    cursor = conn.execute("DELETE FROM stock_requests WHERE id = ?", (request_id,))
    conn.commit()
    return cursor.rowcount

