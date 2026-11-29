from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from exceptions import DatabaseUnavailableError
from repositories.health_repo import ping_db

def check_database(db: Session) -> None:
    try:
        ping_db(db)
    except SQLAlchemyError as exc:
        db.rollback()
        raise DatabaseUnavailableError("database unavailable") from exc