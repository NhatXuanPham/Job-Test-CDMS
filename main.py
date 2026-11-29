import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from routers import api_router
from services.poller_service import start_poller, stop_poller


logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_poller()
    yield
    stop_poller()


app = FastAPI (title="Job Test: Change Data Management Service Project at kSynerX", lifespan=lifespan)

app.include_router(api_router)