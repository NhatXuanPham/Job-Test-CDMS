import concurrent.futures
import sys
import time

import httpx
from sqlalchemy import func, select

from clients.excel_client import make_excel, upload_excel
from clients.webhook_client import send_batch
from config import settings
from database import SessionLocal
from models import Product, ProductChange
from services.poller_service import poll_vietful


def run(workers: int = 100, reqs_per_worker: int = 10):
    res = httpx.get(settings.VIETFUL_API_URL, params={"PageIndex": 0, "PageSize": 30}, timeout=10.0)
    res.raise_for_status()
    items = res.json()
    assert items

    ids = [p["productId"] for p in items]
    excel_bytes = make_excel(items)

    def worker(wid: int) -> tuple[int, int]:
        ok, fail = 0, 0
        with httpx.Client(timeout=60.0) as client:
            for i in range(reqs_per_worker):
                try:
                    if (wid + i) % 5 == 0:
                        if wid % 2 == 1:
                            xl_batch = [
                                dict(p, description=f"xl-w{wid % 6}-r{i}")
                                for p in reversed(items)
                            ]
                            upload_excel(client, make_excel(xl_batch), retries=1)
                        else:
                            upload_excel(client, excel_bytes, retries=1)
                    else:
                        batch = []
                        for p in items:
                            row = dict(p)
                            if i % 2 == 1:
                                row["color"] = "Green" if wid % 2 == 0 else "Blue"
                                row["description"] = f"spike-w{wid % 8}-r{i}"
                            batch.append(row)
                        if wid % 2 == 1:
                            batch.reverse()
                        send_batch(client, batch, retries=1)
                    ok += 1
                except RuntimeError:
                    fail += 1
        return ok, fail

    t0 = time.perf_counter()
    total_ok, total_fail = 0, 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(worker, w) for w in range(workers)]
        poll_futs = [pool.submit(poll_vietful) for _ in range(3)]
        for f in concurrent.futures.as_completed(futures):
            ok, fail = f.result()
            total_ok += ok
            total_fail += fail
        for pf in poll_futs:
            pf.result()

    elapsed = time.perf_counter() - t0
    total = total_ok + total_fail
    print(f"done: {total_ok}/{total} ok, {total_fail} failed in {elapsed:.2f}s ({total / elapsed:.1f} req/s)")

    db = SessionLocal()
    try:
        count = db.scalar(select(func.count()).select_from(Product).where(Product.productId.in_(ids)))
        dups = db.execute(
            select(ProductChange.productId, ProductChange.contentHash, func.count())
            .group_by(ProductChange.productId, ProductChange.contentHash)
            .having(func.count() > 1)
        ).all()
        max_ids = (
            select(func.max(ProductChange.id).label("max_id"))
            .where(ProductChange.productId.in_(ids))
            .group_by(ProductChange.productId)
            .subquery()
        )
        mismatches = db.execute(
            select(Product.productId, Product.currentHash, ProductChange.contentHash)
            .join(ProductChange, Product.productId == ProductChange.productId)
            .join(max_ids, ProductChange.id == max_ids.c.max_id)
            .where(Product.currentHash != ProductChange.contentHash)
        ).all()
        print(
            f"db check: {count}/{len(ids)} products, "
            f"{len(dups)} duplicates, {len(mismatches)} hash mismatches"
        )
        assert total_fail == 0, f"{total_fail} requests failed"
        assert count == len(ids)
        assert len(dups) == 0, f"found {len(dups)} duplicate change logs"
        assert len(mismatches) == 0, f"found {len(mismatches)} state mismatches between products and productChanges"
    finally:
        db.close()


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    r = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    run(w, r)
