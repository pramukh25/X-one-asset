from typing import Dict, Any, List
from app.utils.helpers import execute_stored_procedure
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class CategoryDataLayer:
    def __init__(self, db):
        self.db = db
        self.sp_mapping = settings.stored_procedures

    async def get_asset_type_count(self) -> List[Dict[str, Any]]:
        try:
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["get_asset_type_count"],
                parameters={},
                fetch_all=True
            )
            
            logger.info(f"Fetched {len(result)} asset type counts from database")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_asset_type_count data layer: {str(e)}")
            raise

    async def create_asset_type_category(self, asset_type: str, asset_count: int) -> Dict[str, Any]:
        try:
            parameters = {
                'p_asset_type': asset_type,
                'p_asset_count': asset_count if asset_count is not None else 0
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["create_asset_type_category"],
                parameters=parameters,
                fetch_all=False
            )
            
            logger.info(f"Created new asset type category: {asset_type}")
            return result
            
        except Exception as e:
            logger.error(f"Error in create_asset_type_category data layer: {str(e)}")
            raise