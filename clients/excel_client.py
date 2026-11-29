import io
import json
import time

import httpx
from openpyxl import Workbook

from config import settings
from utils.fake_product_data import make_product

EXCEL_URL = f"{settings.CDMS_API_URL}/api/products/excel"
HEADERS = [
    "productId", "sku", "partnerSKU", "productName", "assetType",
    "hasSerial", "hasExpiration", "color", "size", "description",
    "isActive", "units", "categories",
]


def make_excel(items: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.append(HEADERS)

    for p in items:
        ws.append([
            p["productId"],
            p["sku"],
            p["partnerSKU"],
            p["productName"],
            p["assetType"],
            p["hasSerial"],
            p["hasExpiration"],
            p["color"],
            p["size"],
            p["description"],
            p["isActive"],
            json.dumps(p["units"]) if p["units"] is not None else None,
            json.dumps(p["categories"]) if p["categories"] is not None else None,
        ])

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def upload_excel(client: httpx.Client, excel_bytes: bytes, retries: int = 5) -> dict:
    for attempt in range(retries):
        try:
            files = {
                "file": (
                    "products.xlsx",
                    excel_bytes,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            }
            res = client.post(EXCEL_URL, files=files)
            if res.status_code == 200:
                return res.json()
            print(f"Attempt {attempt + 1} failed: HTTP {res.status_code}")
        except httpx.HTTPError as e:
            print(f"Attempt {attempt + 1} error: {e}")
        time.sleep(2**attempt)

    raise RuntimeError("Excel upload failed after retries")


if __name__ == "__main__":
    items = [make_product(3000 + i, sku_prefix="XL", partner_prefix="P-XL") for i in range(20)]
    items.extend(items[:3])
    with httpx.Client(timeout=15.0) as client:
        print("Upload result:", upload_excel(client, make_excel(items)))
