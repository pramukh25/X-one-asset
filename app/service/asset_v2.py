from typing import Optional, List, Dict, Any
from app.data.asset_v2 import AssetV2DataLayer
from app.models.asset_v2 import AssetV2Filter, EmployeeAssets, AssetDetail
import logging
import re

logger = logging.getLogger(__name__)

class AssetV2Service:
    def __init__(self, db):
        self.asset_v2_data_layer = AssetV2DataLayer(db)

    async def get_assets_by_employee(self, filters: Optional[AssetV2Filter] = None) -> List[EmployeeAssets]:
        try:
            employee_code_filter = None
            if filters and filters.employeeCode:
                match = re.search(r'(\d{4})$', filters.employeeCode.strip())
                employee_code_filter = f"%{match.group(1)}" if match else None
            location_filter = filters.location if filters and filters.location else None  
        
            assets_data = await self.asset_v2_data_layer.get_assets_by_employee(
                employee_code_filter, 
                location_filter  
            )
            
            grouped_data: Dict[str, Dict[str, Any]] = {}
            
            for item in assets_data:
                employee_code = item.get('employeeCode', 'Unknown')
                
                if employee_code not in grouped_data:
                    grouped_data[employee_code] = {
                        'employeeCode': employee_code,
                        'username': item.get('username'),
                        'location': item.get('location'),
                        'designation': item.get('designation'),
                        'division': item.get('division'),
                        'department': item.get('department'),
                        'mobileNumber': item.get('mobileNumber'),
                        'mailId': item.get('mailId'),
                        'assets': []
                    }
                
                asset = {
                    'assetType': item.get('assetType'),
                    'oldAssetId': item.get('oldAssetId'),
                    'newAssetId': item.get('newAssetId'),
                    'purchaseDate': item.get('purchaseDate'),
                    'modelNumber': item.get('modelNumber'),
                    'configuration': item.get('configuration'),
                    'reportingTo': item.get('reportingTo'),
                    'divisionalHead': item.get('divisionalHead'),
                    'warrantyStart': item.get('warrantyStart'),
                    'warrantyEnd': item.get('warrantyEnd'),
                    'dateOfIssue': item.get('dateOfIssue'),
                    'serialNumber': item.get('serialNumber'),
                    'isTagged': item.get('isTagged') 
                }
                
                grouped_data[employee_code]['assets'].append(asset)
            
            result = []
            for employee_code, employee_data in grouped_data.items():
                result.append(EmployeeAssets(
                    employeeCode=employee_data['employeeCode'],
                    username=employee_data['username'],
                    location=employee_data['location'],
                    designation=employee_data['designation'],
                    division=employee_data['division'],
                    department=employee_data['department'],
                    mobileNumber=employee_data['mobileNumber'],
                    mailId=employee_data['mailId'],
                    assets=[AssetDetail(**asset) for asset in employee_data['assets']]
                ))
            
            logger.info(f"Processed {len(result)} employees with assets")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_assets_by_employee service: {str(e)}")
            raise