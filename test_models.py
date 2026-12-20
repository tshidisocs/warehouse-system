from models import SerialStatus, RequestStatus, CATALOG

print(SerialStatus.AVAILABLE.value)
print(SerialStatus.AVAILABLE == "AVAILABLE")
print(RequestStatus.PENDING.value)

for status_class, word in ((SerialStatus, "MISSING"), (RequestStatus, "DONE")):
    try:
        status_class(word)
    except ValueError as error:
        print("not allowed:", error)

print(len(CATALOG))
print(CATALOG["CLIENT_B"]["products"]["PRODUCT_B2"]["models"])