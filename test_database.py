import os
import sqlite3
from database import (
    get_connection,
    insert_user, get_user_by_id, get_user_by_username, update_user, delete_user,
    insert_session, get_session_by_token, delete_session,
    insert_batch, get_batch_by_barcode,
    insert_serial_number, get_serial_number, count_available_serials, get_available_serials,
    allocate_serial, update_serial_number_status, delete_serial_number,
    insert_stock_request, get_stock_request, approve_stock_request,
    complete_stock_request, reject_stock_request, delete_stock_request,
)

NOW = "2026-12-17T09:00:00"
LATER = "2026-12-17T17:00:00"
A = ("CLIENT_A", "PRODUCT_A1", "Model A1s")


def expect_refused(conn, label, function, *args):
    """The database must refuse this call with an IntegrityError."""
    try:
        with conn:
            function(conn, *args)
        print(label, "-> NOT refused (this is a bug)")
    except sqlite3.IntegrityError as error:
        print(label, "-> refused:", error)


conn = get_connection(":memory:")

print("--- 1. users ---")
insert_user(conn, "U1", "Larona", "hash1", "DEPT_X", "X", "Larona Bol", NOW)
row = get_user_by_id(conn, "U1")
print(row["username"], row["department"])
expect_refused(conn, "duplicate username", insert_user, "U2", "Larona", "hash2", "DEPT_W", "W", "Other", NOW)
expect_refused(conn, "duplicate id", insert_user, "U1", "Someone", "hash3", "DEPT_W", "W", "Other", NOW)
expect_refused(conn, "missing username", insert_user, "U3", None, "hash4", "DEPT_W", "W", "Other", NOW)
print(get_user_by_username(conn, "Larona")["id"])
print(get_user_by_username(conn, "Nemo"))
print(update_user(conn, "U1", "Larona Bolele", "X"))
print(get_user_by_id(conn, "U1")["full_name"])
print(update_user(conn, "NO-USER", "Nobody", "X"))
insert_user(conn, "U9", "Temp", "hash9", "DEPT_W", "W", "Temp User", NOW)
print(delete_user(conn, "U9"))
print(delete_user(conn, "U9"))
print(get_user_by_id(conn, "U9"))

print("--- 2. sessions ---")
insert_session(conn, "S1", "token-abc", "U1", LATER)
print(get_session_by_token(conn, "token-abc")["user_id"])
print(get_session_by_token(conn, "no-such-token"))
expect_refused(conn, "duplicate token", insert_session, "S2", "token-abc", "U1", LATER)
expect_refused(conn, "unknown user", insert_session, "S3", "token-x", "NO-USER", LATER)
print(delete_session(conn, "token-abc"))
print(delete_session(conn, "token-abc"))

print("--- 3. batches ---")
with conn:
    insert_batch(conn, "B1", "MFR-0001", *A[:2], A[2], 2, "U1", NOW)
row = get_batch_by_barcode(conn, "MFR-0001")
print(row["barcode"], row["quantity"])
print(get_batch_by_barcode(conn, "MFR-9999"))
expect_refused(conn, "duplicate barcode", insert_batch, "B2", "MFR-0001", *A, 2, "U1", NOW)
expect_refused(conn, "unknown creator", insert_batch, "B3", "MFR-0003", *A, 2, "NO-USER", NOW)

print("--- 4. serial numbers ---")
with conn:
    insert_serial_number(conn, "SN-1", *A, "AVAILABLE", "B1", NOW)
    insert_serial_number(conn, "SN-2", *A, "AVAILABLE", "B1", NOW)
print(get_serial_number(conn, "SN-1")["status"])
print(get_serial_number(conn, "NO-SERIAL"))
expect_refused(conn, "duplicate serial", insert_serial_number, "SN-1", *A, "AVAILABLE", "B1", NOW)
expect_refused(conn, "unknown batch", insert_serial_number, "SN-9", *A, "AVAILABLE", "NO-BATCH", NOW)
expect_refused(conn, "misspelt status", insert_serial_number, "SN-8", *A, "AVAILABEL", "B1", NOW)
print(count_available_serials(conn, *A))
print([s["serial"] for s in get_available_serials(conn, *A)])
print(update_serial_number_status(conn, "SN-2", "SHIPPED"))
print(get_serial_number(conn, "SN-2")["status"])
print(update_serial_number_status(conn, "NO-SERIAL", "SHIPPED"))
print(count_available_serials(conn, *A))
with conn:
    insert_serial_number(conn, "SN-3", *A, "AVAILABLE", "B1", NOW)
print(delete_serial_number(conn, "SN-3"))
print(delete_serial_number(conn, "SN-3"))

print("--- 5. stock requests ---")
with conn:
    insert_stock_request(conn, "R1", *A, 1, "PENDING", "U1", NOW, NOW)
row = get_stock_request(conn, "R1")
print(row["status"], row["approved_by"])
expect_refused(conn, "misspelt status", insert_stock_request, "R9", *A, 1, "DONE", "U1", NOW, NOW)

with conn:
    print(approve_stock_request(conn, "R1", "U1", NOW))
row = get_stock_request(conn, "R1")
print(row["status"], row["approved_by"])
with conn:
    print(approve_stock_request(conn, "R1", "U1", NOW))
    print(approve_stock_request(conn, "NO-REQUEST", "U1", NOW))

with conn:
    print(allocate_serial(conn, "SN-1", "R1"))
row = get_serial_number(conn, "SN-1")
print(row["status"], row["allocated_to_request"])
with conn:
    print(allocate_serial(conn, "SN-1", "R1"))
    insert_serial_number(conn, "SN-4", *A, "AVAILABLE", "B1", NOW)
expect_refused(conn, "allocate to unknown request", allocate_serial, "SN-4", "NO-REQUEST")

with conn:
    print(complete_stock_request(conn, "R1", "U1", NOW))
row = get_stock_request(conn, "R1")
print(row["status"], row["completed_by"])
with conn:
    print(complete_stock_request(conn, "R1", "U1", NOW))

with conn:
    insert_stock_request(conn, "R2", *A, 5, "PENDING", "U1", NOW, NOW)
    insert_stock_request(conn, "R3", *A, 1, "PENDING", "U1", NOW, NOW)
    approve_stock_request(conn, "R2", "U1", NOW)
    print(reject_stock_request(conn, "R2", "U1", "Insufficient stock: requested 5, available 0", NOW))
    print(reject_stock_request(conn, "R3", "U1", "not approved yet", NOW))
row = get_stock_request(conn, "R2")
print(row["status"], row["rejection_reason"])

print("--- 6. foreign keys protect deletes ---")
expect_refused(conn, "delete a request that has a serial", delete_stock_request, "R1")
print(delete_stock_request(conn, "R2"))
print(delete_stock_request(conn, "R2"))
expect_refused(conn, "delete a user who owns a batch", delete_user, "U1")
conn.close()

print("--- 7. persistence in a real file ---")
if os.path.exists("temp_test.db"):
    os.remove("temp_test.db")
conn = get_connection("temp_test.db")
insert_user(conn, "U10", "PersistenceTest", "hash10", "DEPT_W", "W", "Test User", NOW)
conn.close()
conn = get_connection("temp_test.db")
print(get_user_by_id(conn, "U10")["username"])
conn.close()
os.remove("temp_test.db")
