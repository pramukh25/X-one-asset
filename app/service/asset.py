import logging
from typing import List, Optional, Dict, Any
from app.data.asset import AssetDataLayer
from app.models.asset import AssetRead, AssetFilter
from app.models.asset import AssetCreate
from app.models.asset import AssetDelete
from app.models.asset import AssetUpdate


logger = logging.getLogger(__name__)


class AssetService:
    def __init__(self, db):
        self.db = db
        self.asset_data_layer = AssetDataLayer(db)
    
    async def get_assets(
        self, 
        filters: Optional[AssetFilter] = None
    ) -> List[AssetRead]:
        
        try:
            if filters and filters.employeeCode and not self._validate_employee_code(filters.employeeCode):
                raise ValueError("Invalid employee code format")
            
            filter_dict = None
            if filters:
                filter_dict = filters.dict(exclude_unset=True, exclude_none=True)
                filter_dict = {k: v for k, v in filter_dict.items() if v and str(v).strip()}
                logger.info(f"Applied filters: {filter_dict}")
            
            assets_data = await self.asset_data_layer.get_assets(filters=filter_dict)
            assets = [AssetRead(**asset_data) for asset_data in assets_data]
            
            logger.info(f"Service returning {len(assets)} assets")
            return assets
            
        except ValueError as e:
            logger.error(f"Validation error in asset service: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Error in asset service: {str(e)}")
            raise

    async def create_asset(self, asset: AssetCreate):
        asset_dict = asset.dict(exclude_unset=True)
        result = await self.asset_data_layer.create_asset(asset_dict)
        return result
    
    async def delete_asset(self, asset: AssetDelete):
        asset_dict = asset.dict()
        result = await self.asset_data_layer.delete_asset(asset_dict)
        return result
    
    async def update_asset(self, asset: AssetUpdate):
        asset_dict = asset.dict(exclude_unset=True)
        result = await self.asset_data_layer.update_asset(asset_dict)
        return result

    
    def _validate_employee_code(self, employee_code: str) -> bool:
        
        if not employee_code or not employee_code.strip():
            return False
        
        cleaned_code = employee_code.strip()
        return len(cleaned_code) > 0 and len(cleaned_code) <= 45
    
    def _sanitize_filter_value(self, value: Any) -> Optional[str]:

        if value is None:
            return None
        
        cleaned_value = str(value).strip()
        return cleaned_value if cleaned_value else None