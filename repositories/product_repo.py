from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from models import Product


def lock_by_id(db: Session, product_id: int) -> None:
    db.execute(select(func.pg_advisory_xact_lock(product_id)))


def get_by_id(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id, populate_existing=True)


def upsert(db: Session, data: dict, current_hash: str) -> None:
    stmt = (
        insert(Product)
        .values(**data, currentHash=current_hash)
        .on_conflict_do_update(
            index_elements=["productId"],
            set_={**data, "currentHash": current_hash, "updatedAt": func.now()},
        )
    )
    db.execute(stmt)