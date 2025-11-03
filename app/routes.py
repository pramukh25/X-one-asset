from fastapi import APIRouter, Depends, FastAPI
from typing import Optional
from app.controller.asset import AssetController
from app.models.asset import AssetFilter, AssetResponse
from app.utils.helpers import get_db_connection
from contextlib import asynccontextmanager
from app.models.asset import AssetCreate
from app.models.asset import AssetDelete
from app.models.asset import AssetUpdate
from app.models.asset import AssetDownloadRequest

router = APIRouter()

def include_routes(app: FastAPI):
    app.include_router(router, prefix="/api/v1/itsm")
    @app.get("/health")
    async def health_check():
        return {"status": "healthy"}

async def get_db():
    async with get_db_connection() as connection:
        yield connection

def get_controller(controller_class):
    async def _get_controller(db=Depends(get_db)):
        return controller_class(db)
    return _get_controller

@router.post("/asset", tags=["Assets"])
async def get_assets(
    filters: Optional[AssetFilter] = None,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.get_assets(filters=filters)

@router.post("/asset/create", tags=["Assets"])
async def create_asset(
    asset: AssetCreate,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.create_asset(asset)

@router.delete("/asset/delete", tags=["Assets"])
async def delete_asset(
    asset: AssetDelete,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.delete_asset(asset)

@router.put("/asset/update", tags=["Assets"])
async def update_asset(
    asset: AssetUpdate,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.update_asset(asset)

@router.post("/asset/download", tags=["Assets"])
async def download_assets(
    request: AssetDownloadRequest,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.download_assets(request)