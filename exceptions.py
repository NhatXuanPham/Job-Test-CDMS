import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError, IntegrityError, OperationalError, SQLAlchemyError, TimeoutError

logger = logging.getLogger(__name__)


class AppError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class InvalidFileError(AppError):
    def __init__(self, detail: str = "Invalid file"):
        super().__init__(status_code=400, detail=detail)


class DatabaseUnavailableError(AppError):
    def __init__(self, detail: str = "Database unavailable"):
        super().__init__(status_code=503, detail=detail)


async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


async def sqlalchemy_error_handler(_: Request, exc: SQLAlchemyError) -> JSONResponse:
    if isinstance(exc, DataError):
        logger.warning("Database data error: %s", exc)
        return JSONResponse(status_code=400, content={"detail": "Invalid data format or length"})
    if isinstance(exc, IntegrityError):
        logger.warning("Database integrity error: %s", exc)
        return JSONResponse(status_code=409, content={"detail": "Database constraint conflict"})
    if isinstance(exc, (OperationalError, TimeoutError)):
        logger.error("Database unavailable: %s", exc)
        return JSONResponse(status_code=503, content={"detail": "Database unavailable"})

    logger.exception("Unexpected database error", exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal database error"})


async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled error", exc_info=exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, unhandled_error_handler)
