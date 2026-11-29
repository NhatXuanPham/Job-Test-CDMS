from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services.health_service import check_database

router = APIRouter(tags=["health"])

@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    if not check_database(db):
        raise HTTPException(status_code=503, detail="database unavailable")
    return {"status": "oke", "database": "connected"}