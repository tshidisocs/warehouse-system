from enum import Enum


class SerialStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    ALLOCATED = "ALLOCATED"
    SHIPPED = "SHIPPED"

class RequestStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"

CATALOG = {
    "CLIENT_A": {
        "name": "Client A",
        "products": {
            "PRODUCT_A1": {"name": "Product A1", "models": ["Model A1s", "Model A1p"]},
            "PRODUCT_A2": {"name": "Product A2", "models": ["Model A2s"]},
        },
    },

"CLIENT_B": {
        "name": "Client B",
        "products": {
            "PRODUCT_B1": {"name": "Product B1", "models": ["Model B1s", "Model B1p"]},
            "PRODUCT_B2": {"name": "Product B2", "models": ["Model B2s"]},
        },
    },

"CLIENT_C": {
        "name": "Client C",
        "products": {
            "PRODUCT_C1": {"name": "Product C1", "models": ["Model C1s", "Model C1p"]},
            "PRODUCT_C2": {"name": "Product C2", "models": ["Model C2s"]},
        },
    },
}
