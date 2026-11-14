from services import validate_products, count_available, get_summary
from models import SerialStatus

tests = [
    ("CLIENT_A", "PRODUCT_A1", "Model A1s"),
    ("CLIENT_B", "PRODUCT_B1", "Model B1s"),
    ("CLIENT_C", "PRODUCT_C1", "Model C1s"),
    ("CLIENT_A", "PRODUCT_A2", "Model A2s"),
    ("CLIENT_B", "PRODUCT_B1", "Model B1p"),
    ("CLIENT_C", "PRODUCT_C2", "Model C2s"),
    ("CLIENT_Z", "PRODUCT_A1", "Model A1s"),
    ("CLIENT_A", "PRODUCT_B2", "Model A2s"),
    ("CLIENT_A", "PRODUCT_A2", "Model A1s"),
]

serials = [
    {"client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1s", "status": SerialStatus.AVAILABLE},
    {"client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1s", "status": SerialStatus.ALLOCATED},
    {"client_id": "CLIENT_A", "product_id": "PRODUCT_A1", "model": "Model A1p", "status": SerialStatus.AVAILABLE},

    {"client_id": "CLIENT_B", "product_id": "PRODUCT_B1", "model": "Model B1s", "status": SerialStatus.AVAILABLE},
    {"client_id": "CLIENT_B", "product_id": "PRODUCT_B1", "model": "Model B1p", "status": SerialStatus.SHIPPED},
    {"client_id": "CLIENT_B", "product_id": "PRODUCT_B2", "model": "Model B2s", "status": SerialStatus.AVAILABLE},

    {"client_id": "CLIENT_C", "product_id": "PRODUCT_C1", "model": "Model C1s", "status": SerialStatus.AVAILABLE},
    {"client_id": "CLIENT_C", "product_id": "PRODUCT_C1", "model": "Model C1p", "status": SerialStatus.ALLOCATED},
    {"client_id": "CLIENT_C", "product_id": "PRODUCT_C2", "model": "Model C2s", "status": SerialStatus.SHIPPED},
]

print("--- validation ---")


for client_id, product_id, model in tests:
    try:
        validate_products(client_id, product_id, model)
        print("valid")
    except ValueError as error:
        print("not valid:", error)


print("---stock summary---")
summary = get_summary(serials)
for row in summary:
    print(row)
        