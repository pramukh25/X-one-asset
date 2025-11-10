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

    async def create_inventory(self, inventory_dict: Dict[str, Any]) -> Dict[str, Any]:
        try:
            parameters = {
                'p_asset_type': inventory_dict.get('assetType'),
                'p_make_model': inventory_dict.get('makeModel'),
                'p_configuration': inventory_dict.get('configuration'),
                'p_serial_number': inventory_dict.get('serialNumber'),
                'p_location': inventory_dict.get('location'),
                'p_purchase_date': inventory_dict.get('purchaseDate'),
                'p_warranty_start': inventory_dict.get('warrantyStart'),
                'p_warranty_end': inventory_dict.get('warrantyEnd'),
                'p_is_commissioned': 1 if inventory_dict.get('isCommissioned') else 0
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["create_inventory"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"Created inventory item with serial number: {inventory_dict.get('serialNumber')}")
            
            if result and len(result) > 0:
                return result[0] if isinstance(result[0], dict) else {'id': result[0]}
            
            return {'success': True}
            
        except Exception as e:
            logger.error(f"Error in create_inventory data layer: {str(e)}")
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

    async def update_commission_status(self, serial_number: str, is_commissioned: bool) -> Dict[str, Any]:
        try:
            parameters = {
                'p_serial_number': serial_number,
                'p_is_commissioned': 1 if is_commissioned else 0
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["update_inventory_commission_status"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"SP returned result for update commission status: {result}")

            if not result or len(result) == 0:
                logger.warning(f"No result returned for serial number: {serial_number}")
                raise ValueError(f"Asset with serial number {serial_number} not found")

            response_data = result[0] if isinstance(result, list) else result
            
            if isinstance(response_data, list) and len(response_data) > 0:
                response_data = response_data[0]
            
            logger.info(f"Parsed response data: {response_data}")

            if response_data.get('error_code') == 'ASSET_NOT_FOUND':
                error_msg = response_data.get('error_message', f'Asset with serial number {serial_number} not found')
                logger.warning(f"Asset not found: {error_msg}")
                raise ValueError(error_msg)
            
            if response_data.get('status') == 'SUCCESS':
                logger.info(f"Successfully updated commission status for serial number: {serial_number}")
                return {
                    'serialNumber': response_data.get('serialNumber'),
                    'isCommissioned': bool(response_data.get('isCommissioned')),
                    'message': response_data.get('message', 'Commission status updated successfully'),
                    'rowsAffected': response_data.get('rowsAffected', 0)
                }
            
            logger.error(f"Unexpected SP response: {response_data}")
            raise Exception("Unexpected response from stored procedure")
            
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in update_commission_status data layer: {str(e)}")
            raise

    async def delete_inventory_asset(self, serial_number: str) -> Dict[str, Any]:
        try:
            parameters = {
                'p_serial_number': serial_number
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["delete_inventory_asset"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"SP returned result for delete inventory asset: {result}")

            if not result or len(result) == 0:
                logger.warning(f"No result returned for serial number: {serial_number}")
                raise ValueError(f"Asset with serial number {serial_number} not found")

            response_data = result[0] if isinstance(result, list) else result
            
            if isinstance(response_data, list) and len(response_data) > 0:
                response_data = response_data[0]
            
            logger.info(f"Parsed response data: {response_data}")
            
            if response_data.get('error_code') == 'ASSET_NOT_FOUND':
                error_msg = response_data.get('error_message', f'Asset with serial number {serial_number} not found')
                logger.warning(f"Asset not found: {error_msg}")
                raise ValueError(error_msg)
            
            if response_data.get('status') == 'SUCCESS':
                logger.info(f"Successfully deleted asset with serial number: {serial_number}")
                return {
                    'serialNumber': response_data.get('serialNumber', serial_number),
                    'assetType': response_data.get('assetType') or 'Unknown',
                    'message': response_data.get('message', 'Asset deleted successfully'),
                    'rowsDeleted': response_data.get('rowsDeleted', 0)
                }
            
            logger.error(f"Unexpected SP response: {response_data}")
            raise Exception("Unexpected response from stored procedure")
            
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in delete_inventory_asset data layer: {str(e)}")
            raise

    async def get_inventory_for_export(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
        try:
            parameters = {
                'p_asset_type': filters.get('assetType'),
                'p_serial_number': filters.get('serialNumber'),
                'p_location': filters.get('location'),
                'p_is_commissioned': filters.get('isCommissioned')
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["get_inventory_for_export"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"Fetched {len(result)} inventory records for export")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_inventory_for_export data layer: {str(e)}")
            raise