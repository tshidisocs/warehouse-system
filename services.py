from models import CATALOG

def validate_products(client_id, product_id, model):
    if client_id not in CATALOG:
        raise ValueError("Invalid client")
    products = CATALOG[client_id]["products"]
    if product_id not in products:
        raise ValueError("Invalid product")
    if model not in products[product_id]["models"]:
        raise ValueError("Invalid model") 