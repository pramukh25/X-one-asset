from typing import Optional, Dict, Any, List
from app.utils.helpers import execute_stored_procedure
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class AssetV2DataLayer:
    def __init__(self, db):
        self.db = db
        self.sp_mapping = settings.stored_procedures

    async def get_assets_by_employee(self, employee_code_filter: Optional[str] = None, location_filter: Optional[str] = None) -> List[Dict[str, Any]]:
        try:
            parameters = {
                'p_employee_code': employee_code_filter,
                'p_location': location_filter  
            }
        
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["get_assets_by_employee"],
                parameters=parameters,
                fetch_all=True
            )
        
            logger.info(f"Fetched {len(result)} asset records from database")
            return result
        
        except Exception as e:
            logger.error(f"Error in get_assets_by_employee data layer: {str(e)}")
            raise