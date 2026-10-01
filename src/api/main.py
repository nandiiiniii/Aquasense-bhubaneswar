"""
AquaSense Bhubaneswar: FastAPI Application Entry Point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from src.api.routes import router, init_service_state
from src.utils.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AquaSense Bhubaneswar API Server...")
    init_service_state()
    yield
    logger.info("Shutting down AquaSense Bhubaneswar API Server...")

app = FastAPI(
    title="AquaSense Bhubaneswar Groundwater API",
    description="Production-grade AI/ML Groundwater Forecasting & Decision-Support System (v2.0)",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host="0.0.0.0", port=8000, reload=True)
