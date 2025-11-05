from typing import Optional, Dict, Any, List
from app.utils.helpers import execute_stored_procedure
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class InventoryDataLayer:
    def __init__(self, db):
        self.db = db
        self.sp_mapping = settings.stored_procedures

    async def get_inventory(self, asset_type_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        try:
            parameters = {
                'p_asset_type': asset_type_filter
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["get_inventory"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"Fetched {len(result)} inventory records from database")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_inventory data layer: {str(e)}")
            raise

    async def suggest_assets(self, serial_number: str) -> List[Dict[str, Any]]:
        try:
            parameters = {
                'p_serial_number': serial_number
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["suggest_assets"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"Found {len(result)} assets matching serial number: {serial_number}")
            return result
            
        except Exception as e:
            logger.error(f"Error in suggest_assets data layer: {str(e)}")
            raise