from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from repositories.health_repo import ping_db

def check_database(db: Session) -> bool:
    try:
        ping_db(db)
        return True
    except SQLAlchemyError:
        return False