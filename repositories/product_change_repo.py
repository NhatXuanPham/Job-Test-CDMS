from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from models import ProductChange

def exists_hash(db: Session, product_id: int, content_hash: str) -> bool:
    existed = db.scalar(
        select(ProductChange.id).where(
            ProductChange.productId == product_id,
            ProductChange.contentHash == content_hash,
        )
    )
    return existed is not None

def insert_log(db: Session, product_id: int, content_hash: str, source: str, changes: dict) -> int | None:
    stmt = (
        insert(ProductChange)
        .values(
            productId=product_id,
            contentHash=content_hash,
            source=source,
            changes=changes,
        )
        .on_conflict_do_nothing(index_elements=["productId", "contentHash"])
        .returning(ProductChange.id)
    )
    return db.execute(stmt).scalar()