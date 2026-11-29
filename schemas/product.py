from typing import Optional
from pydantic import BaseModel


class ProductSchema(BaseModel):
    productId: int
    sku: Optional[str] = None
    partnerSKU: Optional[str] = None
    productName: Optional[str] = None
    assetType: Optional[str] = None
    hasSerial: bool
    hasExpiration: bool
    color: Optional[str] = None
    size: Optional[str] = None
    description: Optional[str] = None
    isActive: bool
    units: Optional[list[str]] = None
    categories: Optional[list[dict]] = None