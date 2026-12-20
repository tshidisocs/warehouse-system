import auth
import services
from database import get_connection

conn = get_connection(":memory:")
x = auth.create_user(conn, "Larona", "Larona@123", "DEPT_X", "X", "Larona Bolele")
w = auth.create_user(conn, "Lala", "Lala@123", "DEPT_W", "W", "Lala Dube")
y = auth.create_user(conn, "Prod", "Prod@123", "DEPT_Y", "Y", "Production Manager")

A = ("CLIENT_A", "PRODUCT_A1", "Model A1s")


def expect_error(label, function, *args):
    try:
        function(*args)
        print(label, "-> NOT refused (this is a bug)")
    except ValueError as error:
        print(label, "-> refused:", error)


print("--- 1. validation ---")
for combo in (A, ("CLIENT_B", "PRODUCT_B2", "Model B2s"), ("CLIENT_C", "PRODUCT_C1", "Model C1s"),
              ("CLIENT_Z", "PRODUCT_A1", "Model A1s"), ("CLIENT_A", "PRODUCT_B1", "Model A1s"),
              ("CLIENT_A", "PRODUCT_A2", "Model A1s")):
    try:
        services.validate_products(*combo)
        print("valid")
    except ValueError as error:
        print("not valid:", error)

print("--- 2. receive batch ---")
batch = services.receive_batch(conn, "MFR-0001", *A, ["SN-A1S-001", "SN-A1S-002", "SN-A1S-003", "SN-A1S-004"], x["id"])
print(batch["barcode"], batch["quantity"])
print(services.count_available(conn, *A))
print(services.scan_serial(conn, "SN-A1S-001")["status"])
for barcode, scanned in (("MFR-0001", ["SN-T-010"]), ("", ["SN-T-011"]),
                         ("MFR-0002", ["SN-T-004", "SN-T-004"]),
                         ("MFR-0002", ["SN-A1S-001", "SN-T-009"]), ("MFR-0002", [])):
    expect_error(f"barcode {barcode!r}", services.receive_batch, conn, barcode, *A, scanned, x["id"])
expect_error("bad client", services.receive_batch, conn, "MFR-0003", "CLIENT_Z", "PRODUCT_A1", "Model A1s", ["SN-Z-1"], x["id"])
print(services.count_available(conn, *A))

print("--- 3. stock summary ---")
for barcode, combo, serial in (("MFR-0010", ("CLIENT_A", "PRODUCT_A1", "Model A1p"), "SN-A1P-001"),
                               ("MFR-0011", ("CLIENT_A", "PRODUCT_A2", "Model A2s"), "SN-A2S-001"),
                               ("MFR-0012", ("CLIENT_B", "PRODUCT_B1", "Model B1s"), "SN-B1S-001"),
                               ("MFR-0013", ("CLIENT_B", "PRODUCT_B2", "Model B2s"), "SN-B2S-001"),
                               ("MFR-0014", ("CLIENT_C", "PRODUCT_C1", "Model C1s"), "SN-C1S-001")):
    services.receive_batch(conn, barcode, *combo, [serial], x["id"])
for row in services.get_summary(conn):
    print(row["client_id"], row["model"], row["available_count"])

print("--- 4. create request ---")
req = services.create_request(conn, *A, 2, w["id"])
print(req["status"])
expect_error("bad client", services.create_request, conn, "CLIENT_Z", "PRODUCT_A1", "Model A1s", 2, w["id"])
expect_error("zero quantity", services.create_request, conn, *A, 0, w["id"])
expect_error("text quantity", services.create_request, conn, *A, "2", w["id"])

print("--- 5. approve request ---")
approved = services.approve_request(conn, req["id"], y["id"])
print(approved["status"], approved["approved_by"] == y["id"])
expect_error("approve twice", services.approve_request, conn, req["id"], y["id"])
expect_error("unknown request", services.approve_request, conn, "no-such-id", y["id"])

print("--- 6. complete request ---")
done = services.complete_request(conn, req["id"], x["id"])
print(done["status"], done["completed_by"] == x["id"])
print(services.count_available(conn, *A))
print([services.scan_serial(conn, s)["status"] for s in ("SN-A1S-001", "SN-A1S-003")])

big = services.create_request(conn, *A, 5, w["id"])
services.approve_request(conn, big["id"], y["id"])
rejected = services.complete_request(conn, big["id"], x["id"])
print(rejected["status"])
print(rejected["rejection_reason"])
print(services.count_available(conn, *A))

pending = services.create_request(conn, "CLIENT_C", "PRODUCT_C1", "Model C1s", 1, w["id"])
expect_error("complete a PENDING request", services.complete_request, conn, pending["id"], x["id"])
expect_error("complete unknown request", services.complete_request, conn, "no-such-id", x["id"])

print("--- 7. scan serial ---")
for serial in ("SN-A1S-001", "SN-C1S-001", "SN-NOPE"):
    try:
        print(services.scan_serial(conn, serial))
    except ValueError as error:
        print("refused:", error)