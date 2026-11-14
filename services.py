from models import CATALOG, SerialStatus

def validate_products(client_id, product_id, model):
    if client_id not in CATALOG:
        raise ValueError("Invalid client")
    products = CATALOG[client_id]["products"]
    if product_id not in products:
        raise ValueError("Invalid product")
    if model not in products[product_id]["models"]:
        raise ValueError("Invalid model")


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

def count_available(serials_list, client_id, product_id, model):
    count = 0
    for serial in serials_list:
        if (serial["client_id"] == client_id and 
        serial["product_id"] == product_id and
        serial["model"] == model and 
        serial["status"] == SerialStatus.AVAILABLE):
            count += 1
    return count

def get_summary(serials_list):
    summary = []
    for client_id, client in CATALOG.items():
        for product_id, product in client["products"].items():
            for model in product["models"]:
                summary.append({
                    "client_id": client_id,
                    "product_id": product_id,
                    "model": model,
                    "available_count": count_available(serials_list, client_id, product_id, model)
                })
    return summary