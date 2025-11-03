from typing import Optional
from fastapi import HTTPException, status
from app.service.inventory import InventoryService
from app.models.inventory import InventoryFilter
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