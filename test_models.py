
from models import SerialStatus, RequestStatus, CATALOG


print(SerialStatus.AVAILABLE)
print(SerialStatus.AVAILABLE == "AVAILABLE")
print(RequestStatus.PENDING.value)

try:
    SerialStatus("MISSING")
except ValueError as error:
    print("not allowed:", error)

try:
    RequestStatus("DONE")
except ValueError as error:
    print("not allowed:", error)

print(CATALOG["CLIENT_A"]["name"])
print(CATALOG["CLIENT_A"]["products"]["PRODUCT_A1"]["models"])
print(CATALOG["CLIENT_A"]["products"]["PRODUCT_A2"]["name"])

print(CATALOG["CLIENT_B"]["products"]["PRODUCT_B2"]["models"])
print(len(CATALOG))

print(CATALOG["CLIENT_C"]["products"]["PRODUCT_C1"]["models"])