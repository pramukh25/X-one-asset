from typing import Optional, Union, List
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from app.service.inventory import InventoryService
from app.models.inventory import InventoryFilter, UpdateCommissionStatusRequest, InventoryDownloadRequest, InventoryCreate
from app.utils.helpers import api_response
import logging

logger = logging.getLogger(__name__)

class InventoryController:
    def __init__(self, db):
        self.inventory_service = InventoryService(db)

    async def get_inventory(self, filters: Optional[InventoryFilter] = None):
        try:
            inventory_data = await self.inventory_service.get_inventory(filters)
            
            return api_response(
                success=True,
                message="Inventory data retrieved successfully",
                data=[item.dict() for item in inventory_data],
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in get_inventory controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while fetching inventory",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )
    
    async def create_inventory(self, inventory: Union[InventoryCreate, List[InventoryCreate]]):
        """Create single or multiple inventory items"""
        try:
            result = await self.inventory_service.create_inventory(inventory)
            
            return api_response(
                success=True,
                message="Inventory items created successfully",
                data=result,
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in create_inventory controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Failed to create inventory items",
                    error={"code": "INTERNAL_ERROR", "message": str(e)},
                    status_code=500
                )
            )

    async def suggest_assets(self, serial_number: str):
        """Search for assets by serial number"""
        try:
            suggestions = await self.inventory_service.suggest_assets(serial_number)
            
            return api_response(
                success=True,
                message=f"Found {len(suggestions)} matching assets",
                data=[item.dict() for item in suggestions],
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in suggest_assets controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Failed to search assets",
                    error={"code": "INTERNAL_ERROR", "message": str(e)},
                    status_code=500
                )
            )

    async def update_commission_status(self, request: UpdateCommissionStatusRequest):
        """Update the commission status of an inventory asset"""
        try:
            result = await self.inventory_service.update_commission_status(request)
            
            return api_response(
                success=True,
                message="Commission status updated successfully",
                data=result.dict(),
                status_code=200
            )
        
        except ValueError as ve:
            logger.warning(f"Asset not found: {str(ve)}")
            return JSONResponse(
                status_code=404,
                content={
                    "message": str(ve),
                    "status": 400
                }
            )
            
        except Exception as e:
            logger.error(f"Error in update_commission_status controller: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={
                    "message": "Internal server error occurred while updating commission status",
                    "status": 500
                }
            )

    async def delete_inventory_asset(self, serial_number: str):
        """Delete an inventory asset by serial number"""
        try:
            result = await self.inventory_service.delete_inventory_asset(serial_number)
            
            return api_response(
                success=True,
                message="Asset deleted successfully",
                data=result.dict(),
                status_code=200
            )
        
        except ValueError as ve:
            logger.warning(f"Asset not found: {str(ve)}")
            return JSONResponse(
                status_code=404,
                content={
                    "message": str(ve),
                    "status": 400
                }
            )
            
        except Exception as e:
            logger.error(f"Error in delete_inventory_asset controller: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={
                    "message": "Internal server error occurred while deleting asset",
                    "status": 500
                }
            )

    async def download_inventory(self, request: InventoryDownloadRequest):
        """Generate and send CSV export of inventory data"""
        try:
            await self.inventory_service.download_inventory(request)
            
            return api_response(
                success=True,
                message=f"Asset data exported and sent to {request.recipientEmail}",
                data={"recipientEmail": request.recipientEmail},
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in download_inventory controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Failed to generate and send inventory export",
                    error={"code": "INTERNAL_ERROR", "message": str(e)},
                    status_code=500
                )
            )