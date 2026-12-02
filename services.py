import uuid
from datetime import datetime
from models import CATALOG, SerialStatus, RequestStatus


# ---------- Shared check ----------

def validate_products(client_id, product_id, model):
    if client_id not in CATALOG:
        raise ValueError("Invalid client")
    products = CATALOG[client_id]["products"]
    if product_id not in products:
        raise ValueError("Invalid product")
    if model not in products[product_id]["models"]:
        raise ValueError("Invalid model")


# ---------- 1. Dept X receives stock ----------

def receive_batch(serials_list, batches_list, barcode, client_id, product_id, model, scanned_serials, created_by):
    validate_products(client_id, product_id, model)

    if barcode.strip() == "":
        raise ValueError("No batch barcode")

    for existing_batch in batches_list:
        if existing_batch["barcode"] == barcode:
            raise ValueError(f"Batch barcode already received: {barcode}")

    if len(scanned_serials) == 0:
        raise ValueError("No serial numbers scanned")

    seen = []
    for serial in scanned_serials:
        if serial in seen:
            raise ValueError(f"Duplicate serial number in batch: {serial}")
        seen.append(serial)

    for serial in scanned_serials:
        for existing in serials_list:
            if existing["serial"] == serial:
                raise ValueError(f"Already in the system: {serial}")

    batch = {
        "id": str(uuid.uuid4()),
        "barcode": barcode,
        "client_id": client_id,
        "product_id": product_id,
        "model": model,
        "quantity": len(scanned_serials),
        "created_by": created_by,
        "created_at": datetime.now().isoformat(),
    }
    batches_list.append(batch)

    for serial in scanned_serials:
        serials_list.append({
            "serial": serial,
            "client_id": client_id,
            "product_id": product_id,
            "model": model,
            "status": SerialStatus.AVAILABLE,
            "allocated_to_request": None,
            "batch_id": batch["id"],
        })
    return batch


# ---------- 2. How much stock is available ----------

def count_available(serials_list, client_id, product_id, model):
    count = 0
    for serial in serials_list:
        if (serial["client_id"] == client_id and
                serial["product_id"] == product_id and
                serial["model"] == model and
                serial["status"] == SerialStatus.AVAILABLE):
            count += 1
    return count


# ---------- 3. Dept W creates a request ----------

def create_request(requests_list, client_id, product_id, model, quantity, created_by):
    validate_products(client_id, product_id, model)
    if quantity < 1:
        raise ValueError("Quantity must be at least 1")

    request = {
        "id": str(uuid.uuid4()),
        "client_id": client_id,
        "product_id": product_id,
        "model": model,
        "quantity": quantity,
        "status": RequestStatus.PENDING,
        "created_by": created_by,
        "approved_by": None,
        "completed_by": None,
        "rejected_by": None,
        "rejection_reason": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    requests_list.append(request)
    return request


# ---------- 4. Find a request (helper) ----------

def find_request(requests_list, request_id):
    for request in requests_list:
        if request["id"] == request_id:
            return request
    return None


# ---------- 5. Dept Y approves ----------

def approve_request(requests_list, request_id, approved_by):
    request = find_request(requests_list, request_id)
    if request is None:
        raise ValueError("Request not found")
    if request["status"] != RequestStatus.PENDING:
        raise ValueError("Only a PENDING request can be approved")

    request["status"] = RequestStatus.APPROVED
    request["approved_by"] = approved_by
    request["updated_at"] = datetime.now().isoformat()
    return request


# ---------- 6. Pick and mark the units (helper) ----------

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


# ---------- 7. Dept X completes or rejects ----------

def complete_request(requests_list, serials_list, request_id, completed_by):
    request = find_request(requests_list, request_id)
    if request is None:
        raise ValueError("Request not found")
    if request["status"] != RequestStatus.APPROVED:
        raise ValueError("Only an APPROVED request can be completed")

    try:
        allocate_serials(serials_list, request["client_id"], request["product_id"],
                         request["model"], request["quantity"], request_id)
    except ValueError as error:
        request["status"] = RequestStatus.REJECTED
        request["rejected_by"] = completed_by
        request["rejection_reason"] = str(error)
        request["updated_at"] = datetime.now().isoformat()
        return request

    request["status"] = RequestStatus.COMPLETED
    request["completed_by"] = completed_by
    request["updated_at"] = datetime.now().isoformat()
    return request


# ---------- 8. Look up one unit ----------

def scan_serial(serials_list, serial):
    for record in serials_list:
        if record["serial"] == serial:
            client = CATALOG[record["client_id"]]
            product = client["products"][record["product_id"]]
            return {
                "serial": record["serial"],
                "client": client["name"],
                "product": product["name"],
                "model": record["model"],
                "status": record["status"].value,
            }
    raise ValueError("Serial number is not in the system")


# ---------- 9. Stock across all clients ----------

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