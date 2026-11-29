import logging

import httpx
from apscheduler.schedulers.background import BackgroundScheduler
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from config import settings
from database import SessionLocal
from schemas.product import ProductSchema
from services.product_change import process_product

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler()


def poll_vietful():
    page_index = 0
    page_size = settings.POLL_PAGE_SIZE
    fetched = 0
    updated = 0

    try:
        with httpx.Client(timeout=5.0) as client:
            while True:
                res = client.get(
                    settings.VIETFUL_API_URL,
                    params={"PageIndex": page_index, "PageSize": page_size},
                )
                res.raise_for_status()
                batch = res.json()
                if not batch:
                    break

                fetched += len(batch)
                db = SessionLocal()
                try:
                    for raw in batch:
                        try:
                            item = ProductSchema(**raw)
                        except ValidationError:
                            continue
                        if process_product(db, item, "POLLING"):
                            updated += 1
                    db.commit()
                except SQLAlchemyError as e:
                    db.rollback()
                    logger.error("Polling DB error: %s", e)
                    return
                finally:
                    db.close()

                if len(batch) < page_size:
                    break
                page_index += 1

        logger.info("Polled %d products, updated %d", fetched, updated)
    except httpx.HTTPError as e:
        logger.warning("Vietful unreachable: %s", e)


def start_poller():
    scheduler.add_job(
        poll_vietful,
        "interval",
        seconds=settings.POLL_INTERVAL_SECONDS,
        max_instances=1,
    )
    scheduler.start()


def stop_poller():
    if scheduler.running:
        scheduler.shutdown(wait=False)
