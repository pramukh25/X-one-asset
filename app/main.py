import logging
import uvicorn
from fastapi import FastAPI

from app.routes import router, include_routes
from app.config import settings
from app.utils.helpers import create_mysql_pool, close_mysql_pool

logging.basicConfig(level=logging.DEBUG)
logging.getLogger().setLevel(logging.DEBUG)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Arche-ITSM",
    description="IT Service Management System",
    version="v1.0.0"
)

include_routes(app)

@app.on_event("startup")
async def startup_event():
    await create_mysql_pool()
    logger.info("Application started")

@app.on_event("shutdown")
async def shutdown_event():
    await close_mysql_pool()
    logger.info("Application stopped")

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True, log_level="debug")