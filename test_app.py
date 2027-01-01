import os
import unittest

from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import app
from auth import create_user
from database import get_connection


class TestWarehouseAPI(unittest.TestCase):

    # ---------- Setup ----------

    def setUp(self):
        self.previous_testing = app.config["TESTING"]
        app.config["TESTING"] = True

        self.addCleanup(
            app.config.__setitem__,
            "TESTING",
            self.previous_testing
        )

        self.client = app.test_client()

        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = os.path.join(
            self.temp_dir.name, "test_warehouse.db"
        )

        self.patcher = patch(
            "app.get_connection",
            side_effect=lambda: get_connection(self.db_path)
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        conn = get_connection(self.db_path)

        try:
            self.warehouse_user = create_user(
                conn,
                "Larona",
                "Larona@123",
                "DEPT_X",
                "X",
                "Larona Bolele"
            )

            self.finance_user = create_user(
                conn,
                "Lala",
                "Lala@123",
                "DEPT_W",
                "W",
                "Lala Dube"
            )

            self.production_user = create_user(
                conn,
                "Prod",
                "Prod@123",
                "DEPT_Y",
                "Y",
                "Production Manager"
            )

            self.admin_user = create_user(
                conn,
                "Boss",
                "Boss@123",
                "ADMIN",
                "ALL",
                "System Administrator"
            )

        finally:
            conn.close()

    # ---------- Reusable helper methods ----------

    def login_headers(self, username, password):
        response = self.client.post(
            "/api/login",
            json={
                "username": username,
                "password": password
            }
        )

        self.assertEqual(response.status_code, 200)

        token = response.get_json()["token"]

        return {"Authorization": f"Bearer {token}"}

    def batch_payload(self):
        return {
            "barcode": "BATCH001",
            "client_id": "CLIENT_A",
            "product_id": "PRODUCT_A1",
            "model": "Model A1s",
            "scanned_serials": ["SN001", "SN002", "SN003"]
        }

    def receive_test_batch(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.post(
            "/api/batches",
            headers=headers,
            json=self.batch_payload()
        )

        self.assertEqual(response.status_code, 201)

        return response.get_json()["batch"]

    def create_test_request(
        self,
        quantity=2,
        username="Lala",
        password="Lala@123"
    ):
        headers = self.login_headers(username, password)

        response = self.client.post(
            "/api/requests",
            headers=headers,
            json={
                "client_id": "CLIENT_A",
                "product_id": "PRODUCT_A1",
                "model": "Model A1s",
                "quantity": quantity
            }
        )

        self.assertEqual(response.status_code, 201)

        return response.get_json()["request"]

    def approve_test_request(self, request_id):
        headers = self.login_headers("Prod", "Prod@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/approve",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        return response.get_json()["request"]

    def new_user_payload(self):
        return {
            "username": "Employee01",
            "password": "Test@12345",
            "role": "DEPT_X",
            "department": "X",
            "full_name": "Test Employee"
        }

    # ---------- 1. Home endpoint ----------

    def test_home(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["message"],
            "Warehouse System API is running"
        )

    # ---------- 2. Authentication ----------

    def test_login_success(self):
        response = self.client.post(
            "/api/login",
            json={
                "username": "Larona",
                "password": "Larona@123"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.get_json())

    def test_login_wrong_password(self):
        response = self.client.post(
            "/api/login",
            json={
                "username": "Larona",
                "password": "WrongPassword"
            }
        )

        self.assertEqual(response.status_code, 401)

    def test_login_unknown_user(self):
        response = self.client.post(
            "/api/login",
            json={
                "username": "UnknownUser",
                "password": "Test@123"
            }
        )

        self.assertEqual(response.status_code, 401)

    def test_login_missing_password(self):
        response = self.client.post(
            "/api/login",
            json={"username": "Larona"}
        )

        self.assertEqual(response.status_code, 400)

    # ---------- 3. Session management ----------

    def test_me_success(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.get(
            "/api/me",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.get_json()["username"],
            "Larona"
        )

        self.assertEqual(
            response.get_json()["role"],
            "DEPT_X"
        )

        self.assertNotIn("password_hash", response.get_json())

    def test_me_missing_token(self):
        response = self.client.get("/api/me")

        self.assertEqual(response.status_code, 401)

    def test_me_invalid_token(self):
        response = self.client.get(
            "/api/me",
            headers={"Authorization": "Bearer invalid_token"}
        )

        self.assertEqual(response.status_code, 401)

    def test_logout_success(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.post(
            "/api/logout",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

    def test_token_after_logout(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.post(
            "/api/logout",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get(
            "/api/me",
            headers=headers
        )

        self.assertEqual(response.status_code, 401)

    # ---------- 4. Stock summary authorization ----------

    def test_stock_summary_admin(self):
        headers = self.login_headers("Boss", "Boss@123")

        response = self.client.get(
            "/api/stock/summary",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("summary", response.get_json())

    def test_stock_summary_forbidden(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.get(
            "/api/stock/summary",
            headers=headers
        )

        self.assertEqual(response.status_code, 403)

    def test_stock_summary_missing_token(self):
        response = self.client.get("/api/stock/summary")

        self.assertEqual(response.status_code, 401)

    # ---------- 5. Batch receiving ----------

    def test_receive_batch_success(self):
        batch = self.receive_test_batch()

        self.assertEqual(batch["barcode"], "BATCH001")
        self.assertEqual(batch["quantity"], 3)

    def test_receive_duplicate_batch(self):
        self.receive_test_batch()

        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.post(
            "/api/batches",
            headers=headers,
            json=self.batch_payload()
        )

        self.assertEqual(response.status_code, 400)

    def test_receive_empty_serials(self):
        headers = self.login_headers("Larona", "Larona@123")

        payload = self.batch_payload()
        payload["scanned_serials"] = []

        response = self.client.post(
            "/api/batches",
            headers=headers,
            json=payload
        )

        self.assertEqual(response.status_code, 400)

    def test_receive_batch_forbidden(self):
        headers = self.login_headers("Lala", "Lala@123")

        response = self.client.post(
            "/api/batches",
            headers=headers,
            json=self.batch_payload()
        )

        self.assertEqual(response.status_code, 403)

    # ---------- 6. Serial scanning ----------

    def test_scan_serial_success(self):
        self.receive_test_batch()

        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.get(
            "/api/serials/SN001",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        record = response.get_json()["serial"]

        self.assertEqual(record["serial"], "SN001")
        self.assertEqual(record["status"], "AVAILABLE")

    def test_scan_serial_not_found(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.get(
            "/api/serials/UNKNOWN",
            headers=headers
        )

        self.assertEqual(response.status_code, 404)

    def test_scan_serial_forbidden(self):
        headers = self.login_headers("Lala", "Lala@123")

        response = self.client.get(
            "/api/serials/SN001",
            headers=headers
        )

        self.assertEqual(response.status_code, 403)

    # ---------- 7. Full stock request lifecycle ----------

    def test_full_stock_request_lifecycle(self):
        self.receive_test_batch()

        # Finance creates a stock request

        stock_request = self.create_test_request(quantity=2)

        request_id = stock_request["id"]

        self.assertEqual(
            stock_request["status"],
            "PENDING"
        )

        # Production approves the request

        stock_request = self.approve_test_request(request_id)

        self.assertEqual(
            stock_request["status"],
            "APPROVED"
        )

        # Warehouse completes the request

        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/complete",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        stock_request = response.get_json()["request"]

        self.assertEqual(
            stock_request["status"],
            "COMPLETED"
        )

        # Verify inventory allocation

        statuses = []

        for serial in ["SN001", "SN002", "SN003"]:
            response = self.client.get(
                f"/api/serials/{serial}",
                headers=headers
            )

            self.assertEqual(response.status_code, 200)

            record = response.get_json()["serial"]

            statuses.append(record["status"])

        self.assertEqual(statuses.count("ALLOCATED"), 2)
        self.assertEqual(statuses.count("AVAILABLE"), 1)

    # ---------- 8. Insufficient stock ----------

    def test_insufficient_stock(self):
        self.receive_test_batch()

        stock_request = self.create_test_request(quantity=5)

        request_id = stock_request["id"]

        self.approve_test_request(request_id)

        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/complete",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        stock_request = response.get_json()["request"]

        self.assertEqual(
            stock_request["status"],
            "REJECTED"
        )

        self.assertIn(
            "Insufficient stock",
            stock_request["rejection_reason"]
        )

        # Verify that no stock was allocated

        for serial in ["SN001", "SN002", "SN003"]:
            response = self.client.get(
                f"/api/serials/{serial}",
                headers=headers
            )

            self.assertEqual(response.status_code, 200)

            record = response.get_json()["serial"]

            self.assertEqual(record["status"], "AVAILABLE")

    # ---------- 9. Invalid transitions and permissions ----------

    def test_complete_pending_request(self):
        stock_request = self.create_test_request()

        request_id = stock_request["id"]

        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/complete",
            headers=headers
        )

        self.assertEqual(response.status_code, 400)

    def test_approve_request_twice(self):
        stock_request = self.create_test_request()

        request_id = stock_request["id"]

        self.approve_test_request(request_id)

        headers = self.login_headers("Prod", "Prod@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/approve",
            headers=headers
        )

        self.assertEqual(response.status_code, 400)

    def test_approve_request_forbidden(self):
        stock_request = self.create_test_request()

        request_id = stock_request["id"]

        headers = self.login_headers("Lala", "Lala@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/approve",
            headers=headers
        )

        self.assertEqual(response.status_code, 403)

    def test_complete_request_forbidden(self):
        stock_request = self.create_test_request()

        request_id = stock_request["id"]

        self.approve_test_request(request_id)

        headers = self.login_headers("Prod", "Prod@123")

        response = self.client.patch(
            f"/api/requests/{request_id}/complete",
            headers=headers
        )

        self.assertEqual(response.status_code, 403)

    # ---------- 10. Role-based request filtering ----------

    def test_list_requests_by_role(self):
        conn = get_connection(self.db_path)

        try:
            create_user(
                conn,
                "Finance02",
                "Test@123",
                "DEPT_W",
                "W",
                "Finance Employee"
            )

        finally:
            conn.close()

        first_request = self.create_test_request()

        second_request = self.create_test_request(
            username="Finance02",
            password="Test@123"
        )

        first_id = first_request["id"]
        second_id = second_request["id"]

        self.approve_test_request(first_id)

        scenarios = [
            ("Lala", "Lala@123", {first_id}),
            ("Finance02", "Test@123", {second_id}),
            ("Prod", "Prod@123", {first_id, second_id}),
            ("Larona", "Larona@123", {first_id}),
            ("Boss", "Boss@123", {first_id, second_id})
        ]

        for username, password, expected_ids in scenarios:

            with self.subTest(username=username):

                headers = self.login_headers(username, password)

                response = self.client.get(
                    "/api/requests",
                    headers=headers
                )

                self.assertEqual(response.status_code, 200)

                requests = response.get_json()["requests"]

                actual_ids = {
                    record["id"] for record in requests
                }

                self.assertEqual(actual_ids, expected_ids)

    # ---------- 11. Administrator user management ----------

    def test_list_users_admin(self):
        headers = self.login_headers("Boss", "Boss@123")

        response = self.client.get(
            "/api/users",
            headers=headers
        )

        self.assertEqual(response.status_code, 200)

        users = response.get_json()["users"]

        self.assertEqual(len(users), 4)

        for user in users:
            self.assertNotIn("password_hash", user)
            self.assertNotIn("password", user)

    def test_list_users_forbidden(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.get(
            "/api/users",
            headers=headers
        )

        self.assertEqual(response.status_code, 403)

    def test_create_user_success(self):
        headers = self.login_headers("Boss", "Boss@123")

        response = self.client.post(
            "/api/users",
            headers=headers,
            json=self.new_user_payload()
        )

        self.assertEqual(response.status_code, 201)

        user = response.get_json()["user"]

        self.assertEqual(user["username"], "Employee01")
        self.assertEqual(user["role"], "DEPT_X")

        self.assertNotIn("password_hash", user)
        self.assertNotIn("password", user)

        # Verify that the newly created employee can log in

        self.login_headers("Employee01", "Test@12345")

    def test_create_duplicate_user(self):
        headers = self.login_headers("Boss", "Boss@123")

        payload = self.new_user_payload()
        payload["username"] = "Larona"

        response = self.client.post(
            "/api/users",
            headers=headers,
            json=payload
        )

        self.assertEqual(response.status_code, 400)

    def test_create_user_forbidden(self):
        headers = self.login_headers("Larona", "Larona@123")

        response = self.client.post(
            "/api/users",
            headers=headers,
            json=self.new_user_payload()
        )

        self.assertEqual(response.status_code, 403)

    def test_create_user_invalid_department(self):
        headers = self.login_headers("Boss", "Boss@123")

        payload = self.new_user_payload()
        payload["department"] = "W"

        response = self.client.post(
            "/api/users",
            headers=headers,
            json=payload
        )

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()