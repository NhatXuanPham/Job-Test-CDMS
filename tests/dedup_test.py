import random

import httpx
from sqlalchemy import select

from clients.excel_client import make_excel, upload_excel
from clients.webhook_client import send_batch
from database import SessionLocal
from models import ProductChange


def run():
    pid = random.randint(100000, 900000)
    item = {
        "productId": pid,
        "sku": f"SKU-{pid}",
        "partnerSKU": f"P-{pid}",
        "productName": "Kẽm",
        "assetType": "Single",
        "hasSerial": True,
        "hasExpiration": True,
        "color": "Red",
        "size": "XXL",
        "description": "v1",
        "isActive": True,
        "units": ["Box", "Piece"],
        "categories": [{"categoryCode": "C1", "categoryName": "Minerals"}],
    }

    with httpx.Client(timeout=10.0) as client:
        r1 = send_batch(client, [item], retries=1)
        assert r1["updated"] == 1

        r2 = send_batch(client, [item], retries=1)
        assert r2["updated"] == 0

        excel_item = dict(item, color=" Red ", productName=" Kẽm ")
        r3 = upload_excel(client, make_excel([excel_item]), retries=1)
        assert r3["updated"] == 0

        item_v2 = dict(item, color="Blue")
        r4 = send_batch(client, [item_v2], retries=1)
        assert r4["updated"] == 1

        r5 = send_batch(client, [item], retries=1)
        assert r5["updated"] == 0

    db = SessionLocal()
    try:
        logs = db.scalars(
            select(ProductChange)
            .where(ProductChange.productId == pid)
            .order_by(ProductChange.id.asc())
        ).all()
        assert len(logs) == 2
        assert logs[1].changes == {"color": "Blue"}
    finally:
        db.close()

    print("dedup test ok")


if __name__ == "__main__":
    run()
