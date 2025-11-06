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
                fetch_all=True 
            )

            logger.info(f"result of SP is here: {result}")
            
            if not result or len(result) == 0:
                logger.warning(f"Empty result from SP - likely duplicate entry for: {asset_type}")
                raise ValueError(f"Asset type {asset_type} already exists")
            
            if result and len(result) > 0:
                last_result = result[-1] if isinstance(result, list) else result
                
                if isinstance(last_result, dict):
                    if last_result.get('error_code') == 'DUPLICATE_ENTRY':
                        logger.warning(f"Duplicate asset type category: {asset_type}")
                        raise ValueError(last_result.get('error_message', f"Asset type {asset_type} already exists"))
                    
                    if last_result.get('status') == 'SUCCESS':
                        logger.info(f"Created new asset type category: {asset_type}")
                        return last_result
            
            return result
            
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in create_asset_type_category data layer: {str(e)}")
            raise