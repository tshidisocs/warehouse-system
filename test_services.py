from models import SerialStatus
from services import (validate_products, get_summary, allocate_serials, create_request,
                      approve_request, find_request, complete_request, receive_batch, scan_serial)

# ---------- test data ----------

tests = [
    ("CLIENT_A", "PRODUCT_A1", "Model A1s"),
    ("CLIENT_B", "PRODUCT_B2", "Model B2s"),
    ("CLIENT_C", "PRODUCT_C1", "Model C1s"),
    ("CLIENT_Z", "PRODUCT_A1", "Model A1s"),
    ("CLIENT_A", "PRODUCT_B1", "Model A1s"),
    ("CLIENT_A", "PRODUCT_A2", "Model A1s"),
]

serials = [
    {"serial": "SN-A1S-001", "client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},
    {"serial": "SN-A1S-002", "client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},
    {"serial": "SN-A1S-003", "client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},
    {"serial": "SN-A1S-004", "client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1s", "status": SerialStatus.ALLOCATED, "allocated_to_request": "REQ-OLD"},
    {"serial": "SN-A1P-001", "client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1p", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},
    {"serial": "SN-A2S-006", "client_id": "CLIENT_A", "product_id": "PRODUCT_A2", "model": "Model A2s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},

    {"serial": "SN-B1S-001", "client_id": "CLIENT_B", "product_id": "PRODUCT_B1", "model": "Model B1s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},
    {"serial": "SN-B1P-001", "client_id": "CLIENT_B", "product_id": "PRODUCT_B1", "model": "Model B1p", "status": SerialStatus.SHIPPED, "allocated_to_request": "REQ-OLD"},
    {"serial": "SN-B2S-001", "client_id": "CLIENT_B", "product_id": "PRODUCT_B2", "model": "Model B2s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},

    {"serial": "SN-C1S-001", "client_id": "CLIENT_C", "product_id": "PRODUCT_C1", "model": "Model C1s", "status": SerialStatus.AVAILABLE, "allocated_to_request": None},
    {"serial": "SN-C1P-001", "client_id": "CLIENT_C", "product_id": "PRODUCT_C1", "model": "Model C1p", "status": SerialStatus.ALLOCATED, "allocated_to_request": "REQ-OLD"},
    {"serial": "SN-C2S-001", "client_id": "CLIENT_C", "product_id": "PRODUCT_C2", "model": "Model C2s", "status": SerialStatus.SHIPPED, "allocated_to_request": "REQ-OLD"},
]


# ---------- 1. validation ----------

print("--- 1. validation ---")
for client_id, product_id, model in tests:
    try:
        validate_products(client_id, product_id, model)
        print("valid")
    except ValueError as error:
        print("not valid:", error)


# ---------- 2. receive batch (Dept X) ----------

print("--- 2. receive batch ---")
received = []
received_batches = []

batch = receive_batch(received, received_batches, "MFR-0001", "CLIENT_A", "PRODUCT_A1", "Model A1s", ["SN-T-001", "SN-T-002", "SN-T-003"], "warehouse_user")
print(batch["barcode"], batch["quantity"])
print(len(received), len(received_batches))
print(received[0]["batch_id"] == batch["id"])

bad_scans = [
    ("MFR-0001", ["SN-T-010"]),
    ("", ["SN-T-011"]),
    ("MFR-0002", ["SN-T-004", "SN-T-004"]),
    ("MFR-0002", ["SN-T-001", "SN-T-009"]),
    ("MFR-0002", []),
]

for barcode, scanned in bad_scans:
    try:
        receive_batch(received, received_batches, barcode, "CLIENT_A", "PRODUCT_A1", "Model A1s", scanned, "warehouse_user")
    except ValueError as error:
        print("refused:", error)

print(len(received), len(received_batches))


# ---------- 3. stock summary ----------

print("--- 3. stock summary ---")
for row in get_summary(serials):
    print(row)


# ---------- 4. create request (Dept W) ----------

print("--- 4. create request ---")
requests_list = []
req = create_request(requests_list, "CLIENT_A", "PRODUCT_A1", "Model A1s", 2, "finance_user")
print(req["status"].value)
print(len(requests_list))

for client, product, model, qty in (("CLIENT_Z", "PRODUCT_A1", "Model A1s", 2),
                                    ("CLIENT_A", "PRODUCT_A1", "Model A1s", 0)):
    try:
        create_request(requests_list, client, product, model, qty, "finance_user")
    except ValueError as error:
        print("refused:", error)


# ---------- 5. approve request (Dept Y) ----------

print("--- 5. approve request ---")
request = create_request(requests_list, "CLIENT_B", "PRODUCT_B1", "Model B1s", 1, "finance_user")

for attempt in (1, 2):
    try:
        approved = approve_request(requests_list, request["id"], "production_user")
        print(approved["status"].value, approved["approved_by"])
    except ValueError as error:
        print("refused:", error)

try:
    approve_request(requests_list, "no-such-id", "production_user")
except ValueError as error:
    print("refused:", error)


# ---------- 6. allocate serials ----------

print("--- 6. allocate serials ---")
for wanted, request_id in ((2, "REQ-001"), (2, "REQ-002")):
    try:
        result = allocate_serials(serials, "CLIENT_A", "PRODUCT_A1", "Model A1s", wanted, request_id)
        print("allocated:", [s["serial"] for s in result])
    except ValueError as error:
        print("rejected:", error)

print([(s["serial"], s["status"].value, s["allocated_to_request"]) for s in serials[:4]])


# ---------- 7. complete request (Dept X) ----------

print("--- 7. complete request ---")
ok_req = create_request(requests_list, "CLIENT_B", "PRODUCT_B2", "Model B2s", 1, "finance_user")
approve_request(requests_list, ok_req["id"], "production_user")
done = complete_request(requests_list, serials, ok_req["id"], "warehouse_user")
print(done["status"].value, done["completed_by"])

big_req = create_request(requests_list, "CLIENT_B", "PRODUCT_B2", "Model B2s", 5, "finance_user")
approve_request(requests_list, big_req["id"], "production_user")
rejected = complete_request(requests_list, serials, big_req["id"], "warehouse_user")
print(rejected["status"].value, rejected["rejection_reason"])

pending = create_request(requests_list, "CLIENT_C", "PRODUCT_C1", "Model C1s", 1, "finance_user")
try:
    complete_request(requests_list, serials, pending["id"], "warehouse_user")
except ValueError as error:
    print("refused:", error)


# ---------- 8. scan serial ----------

print("--- 8. scan serial ---")
for scanned in ("SN-A1S-001", "SN-A1S-003", "SN-C2S-001", "SN-NOPE"):
    try:
        print(scan_serial(serials, scanned))
    except ValueError as error:
        print("refused:", error)