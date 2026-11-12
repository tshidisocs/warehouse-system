from services import validate_products

tests = [
    ("CLIENT_A", "PRODUCT_A1", "Model A1s"),
    ("CLIENT_B", "PRODUCT_B2", "Model B2s"),
    ("CLIENT_C", "PRODUCT_C1", "Model C1s"),
    ("CLIENT_Z", "PRODUCT_A1", "Model A1s"),
    ("CLIENT_A", "PRODUCT_B1", "Model A1s"),
    ("CLIENT_A", "PRODUCT_A2", "Model A1s"),
]

for client_id, product_id, model in tests:
    try:
        validate_products(client_id, product_id, model)
        print("valid")
    except ValueError as error:
        print("not valid:", error)
        