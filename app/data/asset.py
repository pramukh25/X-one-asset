import logging
from typing import List, Dict, Optional, Any
from app.utils.helpers import execute_stored_procedure, convert_keys_to_camel
from app.config import settings

logger = logging.getLogger(__name__)


class AssetDataLayer:
    def __init__(self, db):
        self.db = db
        self.sp_mapping = settings.stored_procedures
    
    async def get_assets(
        self, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
       
        try:
            parameters = {}
            param_names = [
                'p_employee_code', 'p_serial_number', 'p_username', 'p_location',
                'p_designation', 'p_division', 'p_department', 'p_asset_type', 'p_model_number'
            ]
            
            for param in param_names:
                parameters[param] = None
            
            if filters:
                filter_mapping = {
                    'employeeCode': 'p_employee_code',
                    'serialNumber': 'p_serial_number',
                    'username': 'p_username',
                    'location': 'p_location',
                    'designation': 'p_designation',
                    'division': 'p_division',
                    'department': 'p_department',
                    'assetType': 'p_asset_type',
                    'modelNumber': 'p_model_number'
                }
                
                for filter_key, param_key in filter_mapping.items():
                    if filter_key in filters and filters[filter_key]:
                        parameters[param_key] = filters[filter_key]
            
            logger.info(f"Executing stored procedure with parameters: {parameters}")
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["get_assets"],
                parameters=parameters,
                fetch_all=True
            )
            
            if result:
                if isinstance(result, dict) and len(result) == 1:
                    records = list(result.values())[0]
                else:
                    records = result
                camel_result = [convert_keys_to_camel(record) for record in records]
                logger.info(f"Retrieved {len(camel_result)} asset records")
                return camel_result

            logger.info("No assets found")
            return []
            
        except Exception as e:
            logger.error(f"Error in get_assets: {str(e)}")
            raise
    
    def _camel_to_snake(self, camel_str: str) -> str:
        """Convert camelCase to snake_case."""
        import re
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', camel_str)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()