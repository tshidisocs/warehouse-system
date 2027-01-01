from flask import Flask, request, render_template
from models import CATALOG
from database import get_connection, get_all_users
from services import get_summary, create_request, receive_batch, scan_serial, approve_request, complete_request, list_requests, NotFoundError
from auth import login, get_current_user, require_role, logout, create_user

app = Flask(__name__)


# ---------- Token helper ----------

def get_token():
    authorization = request.headers.get("Authorization", "")
    parts = authorization.split()

    if len(parts) != 2:
        return None

    if parts[0].lower() != "bearer":
        return None

    return parts[1]


# ---------- Home ----------

@app.route("/", methods=["GET"])
def home():
    return {"message": "Warehouse System API is running"}, 200


# ---------- Frontend ----------

@app.route("/warehouse", methods=["GET"])
def warehouse():
    return render_template(
        "warehouse.html",
        catalog=CATALOG
    )


# ---------- Login ----------

@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"error": "Invalid JSON body"}, 400

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return {"error": "Username and password are required"}, 400

    if not username.strip() or not password:
        return {"error": "Username and password are required"}, 400

    conn = get_connection()

    try:
        token = login(conn, username, password)

        return {
            "message": "Login successful",
            "token": token
        }, 200

    except ValueError:
        return {
            "error": "Invalid username or password"
        }, 401

    finally:
        conn.close()


# ---------- Current user ----------

@app.route("/api/me", methods=["GET"])
def api_me():
    token = get_token()

    if token is None:
        return {"error": "Authorization token required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        return {
            "id": user["id"],
            "username": user["username"],
            "role": user["role"],
            "department": user["department"],
            "full_name": user["full_name"]
        }, 200

    finally:
        conn.close()


# ---------- Logout ----------

@app.route("/api/logout", methods=["POST"])
def api_logout():
    token = get_token()

    if token is None:
        return {"error": "Authorization token required"}, 401

    conn = get_connection()

    try:
        success = logout(conn, token)

        if success is False:
            return {"error": "Session not found"}, 401

        return {"message": "Logout successful"}, 200

    finally:
        conn.close()


# ---------- Stock summary ----------

@app.route("/api/stock/summary", methods=["GET"])
def api_stock_summary():
    token = get_token()

    if token is None:
        return {"error": "Authorization token required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["ADMIN"])

        summary = get_summary(conn)

        return {"summary": summary}, 200

    except PermissionError:
        return {"error": "Not allowed"}, 403

    finally:
        conn.close()


# ---------- Create stock request ----------

@app.route("/api/requests", methods=["POST"])
def api_create_request():
    token = get_token()

    if token is None:
        return {"error": "Authorization token required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["DEPT_W"])

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return {"error": "Invalid JSON body"}, 400

        client_id = data.get("client_id")
        product_id = data.get("product_id")
        model = data.get("model")
        quantity = data.get("quantity")
        created_by = user["id"]

        if not isinstance(client_id, str):
            return {"error": "Invalid client ID"}, 400

        if not isinstance(product_id, str):
            return {"error": "Invalid product ID"}, 400

        if not isinstance(model, str):
            return {"error": "Invalid model"}, 400

        if type(quantity) is not int or quantity < 1:
            return {"error": "Quantity must be a positive integer"}, 400

        stock_request = create_request(
            conn,
            client_id,
            product_id,
            model,
            quantity,
            created_by
        )

        return {
            "message": "Stock request created successfully",
            "request": stock_request
        }, 201

    except PermissionError:
        return {"error": "Not allowed"}, 403

    except ValueError as error:
        return {"error": str(error)}, 400

    finally:
        conn.close()


# ---------- Receive batch ----------

@app.route("/api/batches", methods=["POST"])
def api_receive_batch():
    token = get_token()

    if token is None:
        return {"error": "Authorization token required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["DEPT_X"])

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return {"error": "Invalid JSON body"}, 400

        barcode = data.get("barcode")
        client_id = data.get("client_id")
        product_id = data.get("product_id")
        model = data.get("model")
        scanned_serials = data.get("scanned_serials")
        created_by = user["id"]

        if not isinstance(barcode, str):
            return {"error": "Invalid barcode"}, 400

        if not isinstance(client_id, str):
            return {"error": "Invalid client ID"}, 400

        if not isinstance(product_id, str):
            return {"error": "Invalid product ID"}, 400

        if not isinstance(model, str):
            return {"error": "Invalid model"}, 400

        if not isinstance(scanned_serials, list):
            return {"error": "Serial numbers must be a list"}, 400

        if not scanned_serials:
            return {"error": "No serial numbers scanned"}, 400

        for serial in scanned_serials:
            if not isinstance(serial, str) or not serial.strip():
                return {"error": "Invalid serial number"}, 400

        batch = receive_batch(
            conn,
            barcode,
            client_id,
            product_id,
            model,
            scanned_serials,
            created_by
        )

        return {
            "message": "Batch received successfully",
            "batch": batch
        }, 201

    except PermissionError:
        return {"error": "Not allowed"}, 403

    except ValueError as error:
        return {"error": str(error)}, 400

    finally:
        conn.close()


# ---------- Scan serial number ----------

@app.route("/api/serials/<serial>", methods=["GET"])
def api_scan_serial(serial):
    token = get_token()

    if token is None:
        return {"error": "Authorisation is required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["DEPT_X"])

        record = scan_serial(conn, serial)

        return {"serial": record}, 200

    except PermissionError:
        return {"error": "Not allowed"}, 403

    except NotFoundError as error:
        return {"error": str(error)}, 404

    except ValueError as error:
        return {"error": str(error)}, 400

    finally:
        conn.close()


# ---------- Approve stock request ----------

@app.route("/api/requests/<request_id>/approve", methods=["PATCH"])
def api_approve_request(request_id):
    token = get_token()

    if token is None:
        return {"error": "Authorisation is required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["DEPT_Y"])

        approved_by = user["id"]

        stock_request = approve_request(
            conn,
            request_id,
            approved_by
        )

        return {
            "message": "Stock request approved successfully",
            "request": dict(stock_request)
        }, 200

    except PermissionError:
        return {"error": "Not allowed"}, 403

    except NotFoundError as error:
        return {"error": str(error)}, 404

    except ValueError as error:
        return {"error": str(error)}, 400

    finally:
        conn.close()


# ---------- Complete or reject stock request ----------

@app.route("/api/requests/<request_id>/complete", methods=["PATCH"])
def api_complete_request(request_id):
    token = get_token()

    if token is None:
        return {"error": "Authorisation is required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["DEPT_X"])

        completed_by = user["id"]

        stock_request = complete_request(
            conn,
            request_id,
            completed_by
        )

        return {
            "message": "Stock request processed successfully",
            "request": dict(stock_request)
        }, 200

    except PermissionError:
        return {"error": "Not allowed"}, 403

    except NotFoundError as error:
        return {"error": str(error)}, 404

    except ValueError as error:
        return {"error": str(error)}, 400

    finally:
        conn.close()


# ---------- List stock requests ----------

@app.route("/api/requests", methods=["GET"])
def api_list_requests():
    token = get_token()

    if token is None:
        return {"error": "Authorisation is required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        stock_requests = list_requests(conn, user)

        records = [dict(record) for record in stock_requests]

        return {"requests": records}, 200

    except PermissionError:
        return {"error": "Not allowed"}, 403

    finally:
        conn.close()


# ---------- List users ----------

@app.route("/api/users", methods=["GET"])
def api_list_users():
    token = get_token()

    if token is None:
        return {"error": "Authorisation is required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["ADMIN"])

        users = get_all_users(conn)

        records = [dict(record) for record in users]

        return {"users": records}, 200

    except PermissionError:
        return {"error": "Not allowed"}, 403

    finally:
        conn.close()


# ---------- Create user ----------

@app.route("/api/users", methods=["POST"])
def api_create_user():
    token = get_token()

    if token is None:
        return {"error": "Authorization is required"}, 401

    conn = get_connection()

    try:
        user = get_current_user(conn, token)

        if user is None:
            return {"error": "Invalid or expired session"}, 401

        require_role(user, ["ADMIN"])

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return {"error": "Invalid JSON body"}, 400

        username = data.get("username")
        password = data.get("password")
        role = data.get("role")
        department = data.get("department")
        full_name = data.get("full_name")

        if not isinstance(username, str) or not username.strip():
            return {"error": "Invalid username"}, 400

        if not isinstance(password, str) or not password.strip():
            return {"error": "Invalid password"}, 400

        if not isinstance(role, str) or not role.strip():
            return {"error": "Invalid role"}, 400

        if not isinstance(department, str) or not department.strip():
            return {"error": "Invalid department"}, 400

        if not isinstance(full_name, str) or not full_name.strip():
            return {"error": "Invalid full name"}, 400

        new_user = create_user(
            conn,
            username,
            password,
            role,
            department,
            full_name
        )

        return {
            "message": "User created successfully",
            "user": {
                "id": new_user["id"],
                "username": new_user["username"],
                "role": new_user["role"],
                "department": new_user["department"],
                "full_name": new_user["full_name"],
                "created_at": new_user["created_at"]
            }
        }, 201

    except PermissionError:
        return {"error": "Not allowed"}, 403

    except ValueError as error:
        return {"error": str(error)}, 400

    finally:
        conn.close()


# ---------- Run application ----------

if __name__ == "__main__":
    app.run()