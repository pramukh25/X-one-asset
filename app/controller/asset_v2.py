from typing import Optional
from fastapi import HTTPException, status
from app.service.asset_v2 import AssetV2Service
from app.models.asset_v2 import AssetV2Filter
from app.utils.helpers import api_response
import logging

logger = logging.getLogger(__name__)

class AssetV2Controller:
    def __init__(self, db):
        self.asset_v2_service = AssetV2Service(db)

    async def get_assets_by_employee(self, filters: Optional[AssetV2Filter] = None):
        try:
            assets_data = await self.asset_v2_service.get_assets_by_employee(filters)
            
            return api_response(
                success=True,
                message="Assets grouped by employee retrieved successfully",
                data=[item.dict() for item in assets_data],
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in get_assets_by_employee controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while fetching assets",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )