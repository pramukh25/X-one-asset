import logging
import uvicorn
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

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

# Mount static files directory using absolute path
STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True)  # Create if doesn't exist
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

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