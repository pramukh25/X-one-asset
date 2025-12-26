import logging
import uvicorn
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routes import router, include_routes
from app.config import settings
from app.utils.helpers import create_mysql_pool, close_mysql_pool
from app.jobs.db_keepalive import db_keepalive

logging.basicConfig(level=logging.DEBUG)
logging.getLogger().setLevel(logging.DEBUG)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler"""
    await create_mysql_pool()
    db_keepalive.start()
    logger.info("Application started")
    
    yield
    
    await db_keepalive.stop()
    await close_mysql_pool()
    logger.info("Application stopped")

app = FastAPI(
    title="Arche-ITSM",
    description="IT Service Management System",
    version="v1.0.0",
    docs_url="/api/v1/itsm/docs",
    openapi_url="/api/v1/itsm/openapi.json",
    lifespan=lifespan
)

STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True) 
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

include_routes(app)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=7012, log_level="debug")