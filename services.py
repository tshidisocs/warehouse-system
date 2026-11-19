from models import CATALOG, SerialStatus


def validate_products(client_id, product_id, model):
    if client_id not in CATALOG:
        raise ValueError("Invalid client")
    products = CATALOG[client_id]["products"]
    if product_id not in products:
        raise ValueError("Invalid product")
    if model not in products[product_id]["models"]:
        raise ValueError("Invalid model")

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


def allocate_serials(serials_list, client_id, product_id, model, quantity, request_id):
    available = []
    for serial in serials_list:
        if (serial["client_id"] == client_id
                and serial["product_id"] == product_id
                and serial["model"] == model
                and serial["status"] == SerialStatus.AVAILABLE):
            available.append(serial)

    if len(available) < quantity:
        raise ValueError(f"Insufficient stock: requested {quantity}, available {len(available)}")

    chosen = available[:quantity]
    for serial in chosen:
        serial["status"] = SerialStatus.ALLOCATED
        serial["allocated_to_request"] = request_id
    return chosen

