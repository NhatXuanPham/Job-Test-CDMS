from datetime import datetime
from typing import Optional
from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Product(Base):
    __tablename__ = "products"

    productId: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    sku: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    partnerSKU: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    productName: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    assetType: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    hasSerial: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    hasExpiration: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    color: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    isActive: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    units: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    categories: Mapped[Optional[list]] = mapped_column(JSONB, nullable=True)
    currentHash: Mapped[str] = mapped_column(String(64), nullable=False)
    createdAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updatedAt: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )