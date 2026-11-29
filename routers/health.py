from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.health_service import check_database

router = APIRouter(tags=["health"])

@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    check_database(db)
    return {"status": "oke", "database": "connected"}