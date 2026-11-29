from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI

from config import settings
from emulator import router, service

scheduler = BackgroundScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    service.seed_products(settings.EMULATOR_INITIAL_PRODUCTS)
    scheduler.add_job(
        service.mutate_products,
        "interval",
        seconds=settings.EMULATOR_MUTATE_INTERVAL_SECONDS,
    )
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title="Vietful Emulator", lifespan=lifespan)
app.include_router(router.router)