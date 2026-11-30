from sqlalchemy.orm import Session

from models import Product
from repositories import product_change_repo, product_repo
from schemas.product import ProductSchema
from utils.helpers import compute_hash, normalize


def is_new_change(db: Session, current: Product | None, product_id: int, new_hash: str) -> bool:
    if current and current.currentHash == new_hash:
        return False
    return not product_change_repo.exists_hash(db, product_id, new_hash)


def get_changes(current: Product | None, data: dict) -> dict:
    if current is None:
        return data
    return {k: v for k, v in data.items() if getattr(current, k) != v}


def process_product(db: Session, item: ProductSchema, source: str) -> bool:
    data = normalize(item.model_dump())
    new_hash = compute_hash(data)
    current = product_repo.get_by_id(db, item.productId)

    if not is_new_change(db, current, item.productId, new_hash):
        return False

    product_repo.lock_by_id(db, item.productId)
    current = product_repo.get_by_id(db, item.productId)
    if not is_new_change(db, current, item.productId, new_hash):
        return False

    changes = get_changes(current, data)

    change_id = product_change_repo.insert_log(
        db=db,
        product_id=item.productId,
        content_hash=new_hash,
        source=source,
        changes=changes,
    )
    if change_id is None:
        return False

    product_repo.upsert(db, data, new_hash)
    return True


def save_products(db: Session, items: list[ProductSchema], source: str) -> int:
    ordered_items = sorted(items, key=lambda x: x.productId)
    try:
        updated = sum(process_product(db, item, source) for item in ordered_items)
        db.commit()
        return updated
    except Exception:
        db.rollback()
        raise