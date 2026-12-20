import auth
import services
from database import get_connection

conn = get_connection(":memory:")
x = auth.create_user(conn, "Larona", "Larona@123", "DEPT_X", "X", "Larona Bolele")
w = auth.create_user(conn, "Lala", "Lala@123", "DEPT_W", "W", "Lala Dube")
y = auth.create_user(conn, "Prod", "Prod@123", "DEPT_Y", "Y", "Production Manager")

combo = ("CLIENT_A", "PRODUCT_A1", "Model A1s")

print("1. Receive stock")
services.receive_batch(conn, "MFR-1001", *combo, ["F-001", "F-002", "F-003"], x["id"])
print(services.count_available(conn, *combo))

print("2. Finance requests 2 units")
req = services.create_request(conn, *combo, 2, w["id"])
print(req["status"])

print("3. Production approves")
print(services.approve_request(conn, req["id"], y["id"])["status"])

print("4. Warehouse completes")
done = services.complete_request(conn, req["id"], x["id"])
print(done["status"])
print(services.count_available(conn, *combo))
print(services.scan_serial(conn, "F-001")["status"])
print(services.scan_serial(conn, "F-003")["status"])

print("5. A second request for 2 units")
req2 = services.create_request(conn, *combo, 2, w["id"])
services.approve_request(conn, req2["id"], y["id"])
result = services.complete_request(conn, req2["id"], x["id"])
print(result["status"])
print(result["rejection_reason"])
print(services.count_available(conn, *combo))