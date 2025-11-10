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
                'p_designation', 'p_division', 'p_department', 'p_asset_type', 'p_model_number', 'p_is_tagged'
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
                    'modelNumber': 'p_model_number',
                    'isTagged': 'p_is_tagged'
                }
                
                for filter_key, param_key in filter_mapping.items():
                    if filter_key in filters and filters[filter_key] is not None:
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
    
    async def create_asset(self, asset_data: Dict[str, Any]):
        try:
            param_names = [
                'p_employee_code', 'p_serial_number', 'p_username', 'p_date_of_issue', 'p_location',
                'p_designation', 'p_division', 'p_department', 'p_mobile_number', 'p_mail_id',
                'p_asset_type', 'p_old_asset_id', 'p_new_asset_id', 'p_purchase_date', 'p_model_number',
                'p_configuration', 'p_reporting_to', 'p_divisional_head', 'p_warranty_start', 'p_warranty_end'
            ]
            parameters = {name: None for name in param_names}
            mapping = {
                'employeeCode': 'p_employee_code',
                'serialNumber': 'p_serial_number',
                'username': 'p_username',
                'dateOfIssue': 'p_date_of_issue',
                'location': 'p_location',
                'designation': 'p_designation',
                'division': 'p_division',
                'department': 'p_department',
                'mobileNumber': 'p_mobile_number',
                'mailId': 'p_mail_id',
                'assetType': 'p_asset_type',
                'oldAssetId': 'p_old_asset_id',
                'newAssetId': 'p_new_asset_id',
                'purchaseDate': 'p_purchase_date',
                'modelNumber': 'p_model_number',
                'configuration': 'p_configuration',
                'reportingTo': 'p_reporting_to',
                'divisionalHead': 'p_divisional_head',
                'warrantyStart': 'p_warranty_start',
                'warrantyEnd': 'p_warranty_end'
            }
            for k, v in asset_data.items():
                if k in mapping:
                    parameters[mapping[k]] = v
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["create_asset"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"SP returned result for create asset: {result}")
            
            if not result or len(result) == 0:
                logger.warning(f"No result returned for serial number: {asset_data.get('serialNumber')}")
                raise ValueError(f"Serial number {asset_data.get('serialNumber')} not found in inventory")
            
            response_data = result[0] if isinstance(result, list) else result
            if isinstance(response_data, list) and len(response_data) > 0:
                response_data = response_data[0]
            
            logger.info(f"Parsed response data: {response_data}")
            
            if response_data.get('error_code') == 'SERIAL_NOT_FOUND':
                error_msg = response_data.get('error_message', 'Serial number not found in inventory')
                logger.warning(f"Serial not found: {error_msg}")
                raise ValueError(error_msg)
            
            if response_data.get('status') == 'SUCCESS':
                logger.info(f"Successfully created asset and removed from inventory")
                return {
                    'created': True,
                    'serialNumber': response_data.get('serialNumber'),
                    'employeeCode': response_data.get('employeeCode'),
                    'assetType': response_data.get('assetType'),
                    'message': response_data.get('message', 'Asset commissioned successfully')
                }
            
            return {"created": True}
            
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in create_asset data layer: {str(e)}")
            raise
    
    async def delete_asset(self, asset_data: Dict[str, Any]):
        """
        Delete asset by serial number and move to inventory
        """
        try:
            parameters = {
                "p_serial_number": asset_data["serialNumber"]
            }
            
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["delete_asset_by_serial"],
                parameters=parameters,
                fetch_all=True
            )
            
            logger.info(f"SP returned result for delete asset: {result}")
            
            if not result or len(result) == 0:
                logger.warning(f"No result returned for serial number: {asset_data['serialNumber']}")
                raise ValueError(f"Asset not found for serial number {asset_data['serialNumber']}")
            
            response_data = result[0] if isinstance(result, list) else result
            if isinstance(response_data, list) and len(response_data) > 0:
                response_data = response_data[0]
            
            logger.info(f"Parsed response data: {response_data}")
            
            if response_data.get('error_code') == 'ASSET_NOT_FOUND':
                error_msg = response_data.get('error_message', 'Asset not found')
                logger.warning(f"Asset not found: {error_msg}")
                raise ValueError(error_msg)
            
            if response_data.get('status') == 'SUCCESS':
                logger.info(f"Successfully deleted asset and moved to inventory")
                return {
                    'deleted': True,
                    'employeeCode': response_data.get('employeeCode'),
                    'assetType': response_data.get('assetType'),
                    'serialNumber': response_data.get('serialNumber'),
                    'message': response_data.get('message', 'Asset deleted and moved to inventory')
                }
            
            return {"deleted": True}
            
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in delete_asset data layer: {str(e)}")
            raise
    
    async def update_asset(self, asset_data: Dict[str, Any]):
        param_names = [
            'p_employee_code', 'p_asset_type', 'p_serial_number', 'p_username', 'p_date_of_issue', 'p_location',
            'p_designation', 'p_division', 'p_department', 'p_mobile_number', 'p_mail_id', 'p_old_asset_id',
            'p_new_asset_id', 'p_purchase_date', 'p_model_number', 'p_configuration', 'p_reporting_to',
            'p_divisional_head', 'p_warranty_start', 'p_warranty_end'
        ]
        parameters = {name: None for name in param_names}
        mapping = {
            'employeeCode': 'p_employee_code',
            'assetType': 'p_asset_type',
            'serialNumber': 'p_serial_number',
            'username': 'p_username',
            'dateOfIssue': 'p_date_of_issue',
            'location': 'p_location',
            'designation': 'p_designation',
            'division': 'p_division',
            'department': 'p_department',
            'mobileNumber': 'p_mobile_number',
            'mailId': 'p_mail_id',
            'oldAssetId': 'p_old_asset_id',
            'newAssetId': 'p_new_asset_id',
            'purchaseDate': 'p_purchase_date',
            'modelNumber': 'p_model_number',
            'configuration': 'p_configuration',
            'reportingTo': 'p_reporting_to',
            'divisionalHead': 'p_divisional_head',
            'warrantyStart': 'p_warranty_start',
            'warrantyEnd': 'p_warranty_end'
        }
        for k, v in asset_data.items():
            if k in mapping:
                parameters[mapping[k]] = v
        await execute_stored_procedure(
            self.db,
            procedure_name=self.sp_mapping["update_asset"],
            parameters=parameters,
            fetch_all=False
        )
        return {"updated": True}
    
    async def bulk_create_assets(self, assets_data: List[Dict[str, Any]]):
        import json
        assets_json = json.dumps(assets_data)
        parameters = {
            "p_assets_json": assets_json
        }
        result = await execute_stored_procedure(
            self.db,
            procedure_name=self.sp_mapping["bulk_create_assets"],
            parameters=parameters,
            fetch_all=True
        )
        return result
    
    async def get_location_asset_count(self) -> List[Dict[str, Any]]:
        try:
            result = await execute_stored_procedure(
                self.db,
                procedure_name=self.sp_mapping["get_location_asset_count"],
                parameters={},
                fetch_all=True
            )
        
            logger.info(f"Fetched location-wise asset count: {len(result)} locations")
            return result
        
        except Exception as e:
            logger.error(f"Error in get_location_asset_count data layer: {str(e)}")
            raise
    
    def _camel_to_snake(self, camel_str: str) -> str:
        """Convert camelCase to snake_case."""
        import re
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', camel_str)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()