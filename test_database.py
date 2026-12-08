# test_database.py
import os
import sqlite3
from database import get_connection


# ":memory:" = temporary database, so MyApp.db is never touched
conn = get_connection(":memory:")

#1. valid row: should go in
conn.execute("INSERT INTO users (id, username, password_hash, role, department, full_name, created_at) VALUES (?,?,?,?,?,?,?)", 
            ("WLP-001", "Larona", "abc123hash", "DEPT_W", "W", "Larona Bol", "2026-12-06T09:10:00"))


#2. Duplicate username: (new id, same username should fail): UNIQUE should refuse
try:
    conn.execute("INSERT INTO users (id, username, password_hash, role, department, full_name, created_at) VALUES (?,?,?,?,?,?,?)",
                ("WLP-002", "Larona", "other-hash", "DEPT_X", "X", "Ofentse TN", "2026-12-07T00:10:00"))

except sqlite3.IntegrityError as error:
    print("refused (duplicate username error):", error)


# 3. Duplicate id (new username): PRIMARY KEY should refuse
try:
    conn.execute("INSERT INTO users (id, username, password_hash, role, department, full_name, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 ("WLP-001", "Oarona", "some-hash", "DEPT_Y", "Y", "Oarona Mot", "2026-12-06T09:10:00"))
except sqlite3.IntegrityError as error:
    print("refused (duplicate id):", error)


# 4. Missing username: NOT NULL should refuse
try:
    conn.execute("INSERT INTO users (id, username, password_hash, role, department, full_name, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 ("WLP-004", None, "hash4", "DEPT_Y", "Y", "No Username", "2026-12-06T09:15:00"))
except sqlite3.IntegrityError as error:
    print("refused (null username):", error)


# 5. Lookups
print(conn.execute("SELECT username, role FROM users WHERE username = ?", ("Larona",)).fetchone())
print(conn.execute("SELECT username, role FROM users WHERE username = ?", ("Oarona",)).fetchone())

# 6. Only the valid row should be saved
print("users in table:", conn.execute("SELECT COUNT(*) FROM users").fetchone()[0])

conn.close()


conn = get_connection("temp_test.db")
conn.close()

try:
    conn = get_connection("temp_test.db")
    print("second call worked")
    conn.close()
except Exception as error:
    print("second call failed:", error)

os.remove("temp_test.db")

