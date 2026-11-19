from models import SerialStatus
from services import validate_products, get_summary, allocate_serials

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

print("--- validation ---")
for client_id, product_id, model in tests:
    try:
        validate_products(client_id, product_id, model)
        print("valid")
    except ValueError as error:
        print("not valid:", error)

print("--- stock summary ---")
for row in get_summary(serials):
    print(row)

print("--- allocation ---")
for wanted, request_id in ((2, "REQ-001"), (2, "REQ-002")):
    try:
        result = allocate_serials(serials, "CLIENT_A", "PRODUCT_A1", "Model A1s", wanted, request_id)
        print("allocated:", [s["serial"] for s in result])
    except ValueError as error:
        print("rejected:", error)

print([(s["serial"], s["status"].value, s["allocated_to_request"]) for s in serials[:4]])