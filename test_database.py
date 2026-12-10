# test_database.py
import os
import sqlite3
from database import (get_connection, insert_user, get_user_by_id,
                      update_user, delete_user)

# ":memory:" is a temporary database, so warehouse.db is never touched
conn = get_connection(":memory:")

print("1. insert")
insert_user(conn, "WLP-001", "Larona", "abc123hash", "DEPT_W", "W", "Larona Bol", "2026-12-06T09:10:00")
print(get_user_by_id(conn, "WLP-001"))

print("2. duplicate username (new id)")
try:
    insert_user(conn, "WLP-002", "Larona", "other-hash", "DEPT_X", "X", "Ofentse TN", "2026-12-07T00:10:00")
except sqlite3.IntegrityError as error:
    print("refused:", error)

print("3. update")
print(update_user(conn, "WLP-001", "Larona Bolele", "W"))
print(get_user_by_id(conn, "WLP-001"))
print(update_user(conn, "NO-SUCH-ID", "Nobody", "W"))

print("4. delete")
print(delete_user(conn, "WLP-001"))
print(delete_user(conn, "WLP-001"))
print(get_user_by_id(conn, "WLP-001"))
conn.close()

print("5. persistence in a real file")
if os.path.exists("temp_test.db"):
    os.remove("temp_test.db")

conn = get_connection("temp_test.db")
insert_user(conn, "WLP-010", "PersistenceTest", "hash10", "DEPT_W", "W", "Test User", "2026-12-10T10:00:00")
conn.close()

conn = get_connection("temp_test.db")
print(get_user_by_id(conn, "WLP-010"))
conn.close()
os.remove("temp_test.db")

