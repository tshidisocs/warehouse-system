import auth
import services
from database import get_connection, get_serial_number, get_stock_request

conn = get_connection(":memory:")
user = auth.create_user(conn, "Larona", "Larona@123", "DEPT_X", "X", "Larona Bolele")
services.receive_batch(conn, "MFR-1", "CLIENT_A", "PRODUCT_A1", "Model A1s", ["S1", "S2", "S3"], user["id"])
req = services.create_request(conn, "CLIENT_A", "PRODUCT_A1", "Model A1s", 3, user["id"])
services.approve_request(conn, req["id"], user["id"])

real = services.allocate_serial
calls = {"n": 0}

def flaky(conn, serial, request_id):
    calls["n"] += 1
    return 0 if calls["n"] == 2 else real(conn, serial, request_id)

services.allocate_serial = flaky
try:
    services.complete_request(conn, req["id"], user["id"])
except RuntimeError as error:
    print("failed as expected:", error)
finally:
    services.allocate_serial = real

print([get_serial_number(conn, s)["status"] for s in ("S1", "S2", "S3")])
print(get_stock_request(conn, req["id"])["status"])