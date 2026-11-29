from fastapi import FastAPI
from routers import api_router

app = FastAPI (title="Job Test: Change Data Management Service Project at kSynerX")

app.include_router(api_router)