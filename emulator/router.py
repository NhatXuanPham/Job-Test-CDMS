from typing import Optional
from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse

from emulator import service
from schemas.product import ProductSchema

router = APIRouter()


@router.get("/health")
def health():
    return {"status": "oke", "total": len(service.products)}


@router.get("/api/v1/Products", response_model=list[ProductSchema])
def get_products(
    Keyword: Optional[str] = Query(None),
    PartnerSKUs: Optional[str] = Query(None),
    SKUs: Optional[str] = Query(None),
    PageIndex: int = Query(0),
    PageSize: int = Query(10),
):
    if PageIndex < 0 or PageSize <= 0:
        return JSONResponse(
            status_code=400,
            content={"code": "INVALID_PAGINATION", "errorMessage": "Invalid PageIndex or PageSize"},
        )
    return service.filter_products(Keyword, PartnerSKUs, SKUs, PageIndex, PageSize)
