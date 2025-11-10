from fastapi import APIRouter, Depends, FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from typing import Optional, Union, List
from app.controller.asset import AssetController
from app.models.asset import AssetFilter, AssetResponse
from app.utils.helpers import get_db_connection, render_template
from contextlib import asynccontextmanager
from app.models.asset import AssetCreate
from app.models.asset import AssetDelete
from app.models.asset import AssetUpdate
from app.models.asset import AssetDownloadRequest
from app.models.asset import BulkUploadInitiateRequest, BulkUploadSubmitRequest
from app.controller.inventory import InventoryController
from app.models.inventory import InventoryFilter, UpdateCommissionStatusRequest, InventoryDownloadRequest, InventoryCreate
from app.controller.asset_v2 import AssetV2Controller
from app.models.asset_v2 import AssetV2Filter
from app.controller.category import CategoryController
from app.models.category import CreateCategoryRequest
from app.controller.azure_user import AzureUserController
from app.controller.tag import TagController
from app.models.tag import SelfTagRequest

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
    asset: Union[AssetCreate, List[AssetCreate]],
    controller: AssetController = Depends(get_controller(AssetController))
):
    """
    Create single or multiple assets from inventory.
    
    - **Single asset**: Send an object `{...}`
    - **Multiple assets**: Send an array `[{...}, {...}]`
    
    Each asset's serial number is validated against inventory.
    Successfully commissioned assets are removed from inventory and counts are decremented.
    """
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

@router.post("/asset/bulk-upload/initiate", tags=["Assets"])
async def initiate_bulk_upload(
    request: BulkUploadInitiateRequest,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.initiate_bulk_upload(request.userEmail)

@router.get("/asset/bulk-upload/form", tags=["Assets"], response_class=HTMLResponse)
async def bulk_upload_form(requestId: str):
    return render_template('bulk_upload_form.html', {'request_id': requestId})

@router.post("/asset/bulk-upload/submit", tags=["Assets"])
async def submit_bulk_upload(
    request: BulkUploadSubmitRequest,
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.bulk_upload_assets(request.assets)

@router.get("/asset/location-count", tags=["Assets"])
async def get_location_asset_count(
    controller: AssetController = Depends(get_controller(AssetController))
):
    return await controller.get_location_asset_count()

@router.post("/asset_v2", tags=["Assets V2"])
async def get_assets_by_employee(
    filters: Optional[AssetV2Filter] = None,
    controller: AssetV2Controller = Depends(get_controller(AssetV2Controller))
):
    return await controller.get_assets_by_employee(filters)

@router.post("/inventory", tags=["Inventory"])
async def get_inventory(
    filters: Optional[InventoryFilter] = None,
    controller: InventoryController = Depends(get_controller(InventoryController))
):
    return await controller.get_inventory(filters)

@router.post("/inventory/create", tags=["Inventory"])
async def create_inventory(
    inventory: Union[InventoryCreate, List[InventoryCreate]],
    controller: InventoryController = Depends(get_controller(InventoryController))
):
    """
    Add single or multiple inventory items.
    
    - **Single item**: Send an object `{...}`
    - **Multiple items**: Send an array `[{...}, {...}]`
    """
    return await controller.create_inventory(inventory)

@router.post("/inventory/download", tags=["Inventory"])
async def download_inventory(
    request: InventoryDownloadRequest,
    controller: InventoryController = Depends(get_controller(InventoryController))
):
    return await controller.download_inventory(request)

@router.get("/assets/suggest", tags=["Inventory"])
async def suggest_assets(
    serialNumber: str = Query(..., min_length=1, description="Serial number to search for"),
    controller: InventoryController = Depends(get_controller(InventoryController))
):
    """Search for uncommissioned assets by serial number (case-insensitive partial match)"""
    return await controller.suggest_assets(serialNumber)

@router.put("/inventory/commission-status", tags=["Inventory"])
async def update_commission_status(
    request: UpdateCommissionStatusRequest,
    controller: InventoryController = Depends(get_controller(InventoryController))
):
    """Update the commission status of an inventory asset by serial number"""
    return await controller.update_commission_status(request)

@router.delete("/inventory/{serialNumber}", tags=["Inventory"])
async def delete_inventory_asset(
    serialNumber: str,
    controller: InventoryController = Depends(get_controller(InventoryController))
):
    """Delete an inventory asset by serial number"""
    return await controller.delete_inventory_asset(serialNumber)

@router.get("/category/asset-type-count", tags=["Category"])
async def get_asset_type_count(
    controller: CategoryController = Depends(get_controller(CategoryController))
):
    """Get asset type count for all categories"""
    return await controller.get_asset_type_count()

@router.post("/category/create", tags=["Category"])
async def create_asset_type_category(
    request: CreateCategoryRequest,
    controller: CategoryController = Depends(get_controller(CategoryController))
):
    """Create a new asset type category"""
    return await controller.create_asset_type_category(request)

@router.get("/users/suggest", tags=["Users"])
async def suggest_users(
    name: str,
    controller: AzureUserController = Depends(get_controller(AzureUserController))
):
    """Search for Azure AD users by name"""
    return await controller.suggest_users(name)

@router.post("/tag/self-tag", tags=["Tag"])
async def create_self_tag_request(
    request: SelfTagRequest,
    controller: TagController = Depends(get_controller(TagController))
):
    """
    Create a self-tag asset request.
    User submits asset details, IT team gets notified via email for approval.
    """
    return await controller.create_self_tag_request(request)

@router.get("/tag/approve", tags=["Tag"], response_class=HTMLResponse)
async def approve_tag_request(
    employeeCode: str = Query(..., description="Employee code"),
    serialNumber: str = Query(..., description="Serial number"),
    controller: TagController = Depends(get_controller(TagController))
):
    """
    Approve a self-tag request.
    No token required - simplified for mobile app integration.
    Sets is_tagged=1, removes from inventory, decrements count, sends confirmation email.
    """
    return await controller.approve_tag_request(employeeCode, serialNumber)

@router.get("/tag/reject", tags=["Tag"], response_class=HTMLResponse)
async def reject_tag_request(
    employeeCode: str = Query(..., description="Employee code"),
    serialNumber: str = Query(..., description="Serial number"),
    controller: TagController = Depends(get_controller(TagController))
):
    """
    Reject a self-tag request.
    No token required - simplified for mobile app integration.
    Deletes the entry and sends rejection email to user.
    """
    return await controller.reject_tag_request(employeeCode, serialNumber)

@router.post("/tag/approve_v1", tags=["Tag V1"])
async def approve_tag_request_v1(
    employeeCode: str = Query(..., description="Employee code"),
    serialNumber: str = Query(..., description="Serial number"),
    controller: TagController = Depends(get_controller(TagController))
):
    """
    Approve a self-tag request - JSON response for mobile apps.
    Sets is_tagged=1, removes from inventory, decrements count, sends confirmation email.
    """
    return await controller.approve_tag_request_v1(employeeCode, serialNumber)

@router.post("/tag/reject_v1", tags=["Tag V1"])
async def reject_tag_request_v1(
    employeeCode: str = Query(..., description="Employee code"),
    serialNumber: str = Query(..., description="Serial number"),
    controller: TagController = Depends(get_controller(TagController))
):
    """
    Reject a self-tag request - JSON response for mobile apps.
    Deletes the entry and sends rejection email to user.
    """
    return await controller.reject_tag_request_v1(employeeCode, serialNumber)
    """
    Reject a self-tag request.
    No token required - simplified for mobile app integration.
    Deletes the entry and sends rejection email to user.
    """
    return await controller.reject_tag_request(employeeCode, serialNumber)