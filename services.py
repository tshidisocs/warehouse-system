import uuid
import sqlite3
from datetime import datetime
from models import CATALOG, RequestStatus
from database import count_available_serials, get_batch_by_barcode, get_serial_number, insert_batch, insert_serial_number, insert_stock_request, get_stock_request, approve_stock_request, get_available_serials, allocate_serial, complete_stock_request, reject_stock_request, get_all_stock_requests

# ---------- Custom exceptions ----------

class InsufficientStockError(ValueError):
    pass


class NotFoundError(ValueError):
    pass


# ---------- Shared validation ----------

def validate_products(client_id, product_id, model):
    if client_id not in CATALOG:
        raise ValueError("Invalid client")

    products = CATALOG[client_id]["products"]

    if product_id not in products:
        raise ValueError("Invalid product")

    if model not in products[product_id]["models"]:
        raise ValueError("Invalid model")


# ---------- 1. Dept X receives stock ----------

def receive_batch(
    conn, barcode, client_id, product_id,
    model, scanned_serials, created_by
):
    validate_products(client_id, product_id, model)

    if barcode.strip() == "":
        raise ValueError("No batch barcode")

    if get_batch_by_barcode(conn, barcode) is not None:
        raise ValueError(f"Batch barcode already received: {barcode}")

    if len(scanned_serials) == 0:
        raise ValueError("No serial numbers scanned")

    for serial in scanned_serials:
        if not isinstance(serial, str) or not serial.strip():
            raise ValueError("Invalid serial number")

    scanned_serials = [
        serial.strip() for serial in scanned_serials
    ]

    seen = []

    for serial in scanned_serials:
        if serial in seen:
            raise ValueError(
                f"Duplicate serial number in batch: {serial}"
            )

        seen.append(serial)

    for serial in scanned_serials:
        if get_serial_number(conn, serial) is not None:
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

    try:
        with conn:
            insert_batch(
                conn,
                batch["id"],
                batch["barcode"],
                batch["client_id"],
                batch["product_id"],
                batch["model"],
                batch["quantity"],
                batch["created_by"],
                batch["created_at"]
            )

            for serial in scanned_serials:
                insert_serial_number(
                    conn,
                    serial,
                    client_id,
                    product_id,
                    model,
                    "AVAILABLE",
                    batch["id"],
                    batch["created_at"]
                )

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode in (
            sqlite3.SQLITE_CONSTRAINT_UNIQUE,
            sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY
        ):
            raise ValueError(
                "Batch or serial number already exists"
            ) from error

        raise

    return batch


# ---------- 2. Count available stock ----------

def count_available(conn, client_id, product_id, model):
    return count_available_serials(
        conn,
        client_id,
        product_id,
        model
    )


# ---------- 3. Dept W creates a request ----------

def create_request(
    conn, client_id, product_id,
    model, quantity, created_by
):
    validate_products(client_id, product_id, model)

    if type(quantity) is not int or quantity < 1:
        raise ValueError("Quantity must be a positive integer")

    now = datetime.now().isoformat()

    request = {
        "id": str(uuid.uuid4()),
        "client_id": client_id,
        "product_id": product_id,
        "model": model,
        "quantity": quantity,
        "status": RequestStatus.PENDING.value,
        "created_by": created_by,
        "approved_by": None,
        "completed_by": None,
        "rejected_by": None,
        "rejection_reason": None,
        "created_at": now,
        "updated_at": now,
    }

    with conn:
        insert_stock_request(
            conn,
            request["id"],
            request["client_id"],
            request["product_id"],
            request["model"],
            request["quantity"],
            request["status"],
            request["created_by"],
            request["created_at"],
            request["updated_at"]
        )

    return request


# ---------- 4. Find a stock request ----------

def find_request(conn, request_id):
    return get_stock_request(conn, request_id)


# ---------- 5. Dept Y approves a request ----------

def approve_request(conn, request_id, approved_by):
    request = find_request(conn, request_id)

    if request is None:
        raise NotFoundError("Request not found")

    if request["status"] != RequestStatus.PENDING.value:
        raise ValueError("Only a PENDING request can be approved")

    updated_at = datetime.now().isoformat()

    with conn:
        affected_rows = approve_stock_request(
            conn,
            request_id,
            approved_by,
            updated_at
        )

        if affected_rows == 0:
            raise ValueError("Request could not be approved")

        request = find_request(conn, request_id)

    return request


# ---------- 6. Allocate available serial numbers ----------

def allocate_serials(
    conn, client_id, product_id,
    model, quantity, request_id
):
    if type(quantity) is not int or quantity < 1:
        raise ValueError("Quantity must be a positive integer")

    available = get_available_serials(
        conn,
        client_id,
        product_id,
        model
    )

    if len(available) < quantity:
        raise InsufficientStockError(
            f"Insufficient stock: requested {quantity}, "
            f"available {len(available)}"
        )

    chosen = available[:quantity]
    allocated = []

    for serial in chosen:
        affected_rows = allocate_serial(
            conn,
            serial["serial"],
            request_id
        )

        if affected_rows == 0:
            raise RuntimeError(
                "Serial number could not be allocated"
            )

        updated_serial = get_serial_number(
            conn,
            serial["serial"]
        )

        allocated.append(updated_serial)

    return allocated


# ---------- 7. Dept X completes or rejects a request ----------

def complete_request(conn, request_id, completed_by):

    with conn:
        conn.execute("BEGIN IMMEDIATE")

        request = find_request(conn, request_id)

        if request is None:
            raise NotFoundError("Request not found")

        if request["status"] != RequestStatus.APPROVED.value:
            raise ValueError(
                "Only an APPROVED request can be completed"
            )

        updated_at = datetime.now().isoformat()

        try:
            allocate_serials(
                conn,
                request["client_id"],
                request["product_id"],
                request["model"],
                request["quantity"],
                request_id
            )

        except InsufficientStockError as error:
            affected_rows = reject_stock_request(
                conn,
                request_id,
                completed_by,
                str(error),
                updated_at
            )

            if affected_rows == 0:
                raise RuntimeError(
                    "Request could not be rejected"
                )

        else:
            affected_rows = complete_stock_request(
                conn,
                request_id,
                completed_by,
                updated_at
            )

            if affected_rows == 0:
                raise RuntimeError(
                    "Request could not be completed"
                )

        request = find_request(conn, request_id)

    return request


# ---------- 8. Scan an individual serial number ----------

def scan_serial(conn, serial):
    record = get_serial_number(conn, serial)

    if record is None:
        raise NotFoundError(
            "Serial number is not in the system"
        )

    client = CATALOG[record["client_id"]]
    product = client["products"][record["product_id"]]

    return {
        "serial": record["serial"],
        "client": client["name"],
        "product": product["name"],
        "model": record["model"],
        "status": record["status"],
    }


# ---------- 9. List requests by user role ----------

def list_requests(conn, user):
    if user is None:
        raise PermissionError("Not logged in")

    requests = get_all_stock_requests(conn)

    # Administrator: all requests

    if user["role"] == "ADMIN":
        return requests

    # Finance: own requests

    if user["role"] == "DEPT_W":
        filtered_requests = []

        for request in requests:
            if request["created_by"] == user["id"]:
                filtered_requests.append(request)

        return filtered_requests

    # Production: pending and personally approved requests

    if user["role"] == "DEPT_Y":
        filtered_requests = []

        for request in requests:
            if (
                request["status"] == "PENDING"
                or request["approved_by"] == user["id"]
            ):
                filtered_requests.append(request)

        return filtered_requests

    # Warehouse: approved, completed and rejected requests

    if user["role"] == "DEPT_X":
        filtered_requests = []

        for request in requests:
            if request["status"] in [
                "APPROVED",
                "COMPLETED",
                "REJECTED"
            ]:
                filtered_requests.append(request)

        return filtered_requests

    raise PermissionError("Not allowed")


# ---------- 10. Stock summary across all clients ----------

def get_summary(conn):
    summary = []

    for client_id, client in CATALOG.items():
        for product_id, product in client["products"].items():
            for model in product["models"]:
                summary.append({
                    "client_id": client_id,
                    "product_id": product_id,
                    "model": model,
                    "available_count": count_available(
                        conn,
                        client_id,
                        product_id,
                        model
                    ),
                })

    return summary