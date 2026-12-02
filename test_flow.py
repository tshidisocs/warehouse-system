from services import (receive_batch, create_request, approve_request,
                      complete_request, scan_serial, count_available)

serials = []
batches = []
requests_list = []

print("1. Receive stock")
receive_batch(serials, batches, "MFR-1001", "CLIENT_A", "PRODUCT_A1", "Model A1s",
              ["F-001", "F-002", "F-003"], "warehouse_user")
print(count_available(serials, "CLIENT_A", "PRODUCT_A1", "Model A1s"))

print("2. Finance requests 2 units")
req = create_request(requests_list, "CLIENT_A", "PRODUCT_A1", "Model A1s", 2, "finance_user")
print(req["status"].value)

print("3. Production approves")
approve_request(requests_list, req["id"], "production_user")
print(req["status"].value)

print("4. Warehouse completes")
done = complete_request(requests_list, serials, req["id"], "warehouse_user")
print(done["status"].value)
print(count_available(serials, "CLIENT_A", "PRODUCT_A1", "Model A1s"))
print(scan_serial(serials, "F-001")["status"])
print(scan_serial(serials, "F-003")["status"])

print("5. A second request for 2 units")
req2 = create_request(requests_list, "CLIENT_A", "PRODUCT_A1", "Model A1s", 2, "finance_user")
approve_request(requests_list, req2["id"], "production_user")
result = complete_request(requests_list, serials, req2["id"], "warehouse_user")
print(result["status"].value)
print(result["rejection_reason"])
print(count_available(serials, "CLIENT_A", "PRODUCT_A1", "Model A1s"))