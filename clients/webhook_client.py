import random
import time

import httpx

from config import settings
from utils.fake_product_data import COLORS, fake, make_product

WEBHOOK_URL = f"{settings.CDMS_API_URL}/api/products/webhook"


def send_batch(client: httpx.Client, payload: list[dict], retries: int = 5) -> dict:
    for attempt in range(retries):
        try:
            res = client.post(WEBHOOK_URL, json=payload)
            if res.status_code == 200:
                return res.json()
            print(f"Attempt {attempt + 1} failed: HTTP {res.status_code}")
        except httpx.HTTPError as e:
            print(f"Attempt {attempt + 1} error: {e}")
        time.sleep(2**attempt)

    raise RuntimeError("Webhook delivery failed after retries")


def run(batches: int = 5, batch_size: int = 10, start_id: int = 2000):
    sent: list[dict] = []
    next_id = start_id

    with httpx.Client(timeout=10.0) as client:
        for i in range(batches):
            payload = []
            for _ in range(batch_size):
                r = random.random()
                if sent and r < 0.3:
                    payload.append(dict(random.choice(sent)))
                elif sent and r < 0.6:
                    item = dict(random.choice(sent))
                    item["color"] = random.choice(COLORS)
                    item["description"] = fake.sentence()
                    payload.append(item)
                else:
                    item = make_product(next_id, sku_prefix="WH", partner_prefix="P-WH")
                    next_id += 1
                    sent.append(item)
                    payload.append(item)

            result = send_batch(client, payload)
            print(f"Batch {i + 1}/{batches}: {result}")
            time.sleep(0.5)


if __name__ == "__main__":
    run()
