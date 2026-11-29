import random
from typing import Optional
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

products: dict[int, dict] = {}
next_id = 1


def make_product(product_id: int) -> dict:
    return {
        "productId": product_id,
        "sku": f"SKU-{product_id:04d}",
        "partnerSKU": f"P-{product_id:04d}",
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


def seed_products(count: int):
    global next_id
    products.clear()
    next_id = 1
    for _ in range(count):
        products[next_id] = make_product(next_id)
        next_id += 1


def filter_products(
    keyword: Optional[str],
    partner_skus: Optional[str],
    skus: Optional[str],
    page_index: int,
    page_size: int,
) -> list[dict]:
    items = [products[k] for k in sorted(products)]

    if keyword:
        kw = keyword.lower()
        items = [
            p for p in items
            if kw in (p["sku"] or "").lower() or kw in (p["productName"] or "").lower()
        ]
    if skus:
        sku_list = [s.strip() for s in skus.split(",")]
        items = [p for p in items if p["sku"] in sku_list]
    if partner_skus:
        p_list = [s.strip() for s in partner_skus.split(",")]
        items = [p for p in items if p["partnerSKU"] in p_list]

    start = page_index * page_size
    return items[start : start + page_size]


def mutate_products(update_count: int = 3, create_count: int = 1):
    global next_id
    ids = list(products.keys())
    for pid in random.sample(ids, k=min(update_count, len(ids))):
        p = products[pid]
        p["color"] = random.choice(COLORS)
        p["description"] = fake.sentence()

    for _ in range(create_count):
        products[next_id] = make_product(next_id)
        next_id += 1