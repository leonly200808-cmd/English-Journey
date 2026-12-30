from fastapi import FastAPI

from app.api.router import api_router

app = FastAPI(
    title="English Journey API",
    version="0.1.0",
    description="Local-first English learning application API.",
)

app.include_router(api_router, prefix="/api")
