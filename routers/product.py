import logging
from zipfile import BadZipFile

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from openpyxl.utils.exceptions import InvalidFileException
from sqlalchemy.exc import DataError, IntegrityError, OperationalError, SQLAlchemyError, TimeoutError
from sqlalchemy.orm import Session

from database import get_db
from schemas.product import ProductSchema
from services.excel_service import parse_excel
from services.product_change import process_product

logger = logging.getLogger("cdms.product")
router = APIRouter(prefix="/api/products", tags=["products"])


def _save_products(db: Session, items: list[ProductSchema], source: str) -> int:
    try:
        updated = sum(process_product(db, item, source) for item in items)
        db.commit()
        return updated
    except DataError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Invalid data format or length")
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Database constraint conflict")
    except (OperationalError, TimeoutError):
        db.rollback()
        raise HTTPException(status_code=503, detail="Database unavailable")
    except SQLAlchemyError:
        db.rollback()
        logger.exception("Unexpected database error")
        raise HTTPException(status_code=500, detail="Internal database error")


@router.post("/webhook")
def receive_webhook(items: list[ProductSchema], db: Session = Depends(get_db)):
    updated = _save_products(db, items, "WEBHOOK")
    return {
        "received": len(items),
        "updated": updated,
        "skipped": len(items) - updated,
    }


@router.post("/excel")
async def upload_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Only .xlsx files are supported")

    content = await file.read()
    try:
        items, errors = parse_excel(content)
    except (BadZipFile, InvalidFileException):
        raise HTTPException(status_code=400, detail="Invalid or corrupted .xlsx file")

    updated = _save_products(db, items, "EXCEL")
    return {
        "received": len(items),
        "updated": updated,
        "skipped": len(items) - updated,
        "errors": errors,
    }