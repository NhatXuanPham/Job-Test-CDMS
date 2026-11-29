import random
from faker import Faker

fake = Faker()

ASSET_TYPES = ["Single", "Bundle", "MultipleBarcodes"]
COLORS = ["Red", "Blue", "Green", "Black", "White", None]
SIZES = ["S", "M", "L", "XL", "XXL", None]
UNITS = ["Piece", "Box", "Pack", "Bottle"]
CATEGORIES = [
    {"categoryCode": "C1", "categoryName": "Electronics"},
    {"categoryCode": "C2", "categoryName": "Food"},
    {"categoryCode": "C3", "categoryName": "Fashion"},
]


def make_product(product_id: int, sku_prefix: str = "SKU", partner_prefix: str = "P") -> dict:
    return {
        "productId": product_id,
        "sku": f"{sku_prefix}-{product_id:04d}",
        "partnerSKU": f"{partner_prefix}-{product_id:04d}",
        "productName": fake.word().capitalize() + " " + fake.word(),
        "assetType": random.choice(ASSET_TYPES),
        "hasSerial": fake.boolean(),
        "hasExpiration": fake.boolean(),
        "color": random.choice(COLORS),
        "size": random.choice(SIZES),
        "description": fake.sentence(),
        "isActive": True,
        "units": random.sample(UNITS, k=random.randint(1, 2)),
        "categories": [random.choice(CATEGORIES)],
    }
