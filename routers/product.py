from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from schemas.product import ProductSchema
from services.excel_service import parse_excel
from services.product_change import save_products

router = APIRouter(prefix="/api/products", tags=["products"])


@router.post("/webhook")
def receive_webhook(items: list[ProductSchema], db: Session = Depends(get_db)):
    updated = save_products(db, items, "WEBHOOK")
    return {
        "received": len(items),
        "updated": updated,
        "skipped": len(items) - updated,
    }


@router.post("/excel")
async def upload_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    items, errors = parse_excel(content, filename=file.filename or "")
    updated = save_products(db, items, "EXCEL")
    return {
        "received": len(items),
        "updated": updated,
        "skipped": len(items) - updated,
        "errors": errors,
    }