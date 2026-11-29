from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

class ProductChange(Base):
    __tablename__ = "productChanges"
    __table_args__ = (
        UniqueConstraint("productId", "contentHash"),
    )
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    productId: Mapped[int] = mapped_column(
        Integer, ForeignKey("products.productId", deferrable=True, initially="DEFERRED"), nullable=False, index=True
    )
    contentHash: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(20), nullable=False)
    changes: Mapped[dict] = mapped_column(JSONB, nullable=False)
    timeStamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )