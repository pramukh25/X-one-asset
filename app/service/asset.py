import logging
from typing import List, Optional, Dict, Any
from app.data.asset import AssetDataLayer
from app.models.asset import AssetRead, AssetFilter
from app.models.asset import AssetCreate
from app.models.asset import AssetDelete
from app.models.asset import AssetUpdate
from app.utils.csv_generator import generate_csv_from_assets, csv_to_base64
from app.utils.graph_client import graph_client
from app.utils.helpers import render_template, generate_request_id
from app.config import settings
from datetime import datetime
from app.models.asset import LocationAssetCount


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
                filter_dict = {k: v for k, v in filter_dict.items() 
                              if v is not None and (not isinstance(v, str) or str(v).strip())}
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
        try:
            asset_dict = asset.dict(exclude_unset=True)
            result = await self.asset_data_layer.create_asset(asset_dict)
            return result
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in create_asset service: {str(e)}")
            raise
    
    async def create_assets_batch(self, assets: List[AssetCreate]):
        """
        Create multiple assets from inventory with validation.
        Returns detailed results for each asset.
        """
        results = {
            'successful': [],
            'failed': []
        }
        
        for idx, asset in enumerate(assets):
            try:
                asset_dict = asset.dict(exclude_unset=True)
                result = await self.asset_data_layer.create_asset(asset_dict)
                results['successful'].append({
                    'index': idx,
                    'serialNumber': asset_dict.get('serialNumber'),
                    'employeeCode': asset_dict.get('employeeCode'),
                    'result': result
                })
                logger.info(f"Successfully created asset {idx + 1}/{len(assets)}: {asset_dict.get('serialNumber')}")
            except ValueError as ve:
                results['failed'].append({
                    'index': idx,
                    'serialNumber': asset_dict.get('serialNumber'),
                    'employeeCode': asset_dict.get('employeeCode'),
                    'error': str(ve),
                    'errorCode': 'SERIAL_NOT_FOUND'
                })
                logger.warning(f"Failed to create asset {idx + 1}/{len(assets)}: {str(ve)}")
            except Exception as e:
                results['failed'].append({
                    'index': idx,
                    'serialNumber': asset_dict.get('serialNumber'),
                    'employeeCode': asset_dict.get('employeeCode'),
                    'error': str(e),
                    'errorCode': 'INTERNAL_ERROR'
                })
                logger.error(f"Error creating asset {idx + 1}/{len(assets)}: {str(e)}")
        
        return results
    
    async def delete_asset(self, asset: AssetDelete):
        try:
            asset_dict = asset.dict()
            result = await self.asset_data_layer.delete_asset(asset_dict)
            return result
        except ValueError as ve:
            raise ve
        except Exception as e:
            logger.error(f"Error in delete_asset service: {str(e)}")
            raise
    
    async def update_asset(self, asset: AssetUpdate):
        asset_dict = asset.dict(exclude_unset=True)
        result = await self.asset_data_layer.update_asset(asset_dict)
        return result
    
    async def download_assets(self, filters: Optional[AssetFilter], recipient_email: str):
        try:
            assets = await self.get_assets(filters=filters)
            
            assets_data = [asset.dict() for asset in assets]
            
            csv_content = generate_csv_from_assets(assets_data)
            csv_base64 = csv_to_base64(csv_content)
            
            attachment = {
                "@odata.type": "#microsoft.graph.fileAttachment",
                "name": "assets_export.csv",
                "contentBytes": csv_base64,
                "contentType": "text/csv"
            }
            
            email_body = render_template('asset_download.html', {
                'record_count': len(assets_data),
                'export_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            email_result = await graph_client.send_email(
                to_email=recipient_email,
                subject="Asset Export - Arche-ITSM",
                body_html=email_body,
                attachments=[attachment]
            )
            
            if not email_result.get("success"):
                raise Exception(f"Email sending failed: {email_result.get('error')}")
            
            return {
                "recordCount": len(assets_data),
                "sentTo": recipient_email,
                "exportedAt": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in download_assets service: {str(e)}")
            raise
    
    async def initiate_bulk_upload(self, user_email: str):
        try:
            request_id = generate_request_id()
            
            upload_form_url = f"{settings.base_url}/api/v1/itsm/asset/bulk-upload/form?requestId={request_id}"
            #upload_form_url = f"http://{settings.host}:{settings.port}/api/v1/itsm/asset/bulk-upload/form?requestId={request_id}"
            
            email_body = render_template('bulk_upload_initiation.html', {
                'request_id': request_id,
                'user_email': user_email,
                'initiated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'upload_form_url': upload_form_url
            })
            
            email_result = await graph_client.send_email(
                to_email=user_email,
                subject="Bulk Upload Initiated - Arche-ITSM",
                body_html=email_body,
                attachments=None
            )
            
            if not email_result.get("success"):
                raise Exception(f"Email sending failed: {email_result.get('error')}")
            
            return {
                "requestId": request_id,
                "userEmail": user_email,
                "uploadFormUrl": upload_form_url,
                "initiatedAt": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in initiate_bulk_upload service: {str(e)}")
            raise
    
    async def bulk_upload_assets(self, assets: List[AssetCreate]):
        try:
            assets_data = [asset.dict(exclude_unset=True) for asset in assets]
            
            result = await self.asset_data_layer.bulk_create_assets(assets_data)
            
            inserted_count = len(assets_data)
            if result and len(result) > 0:
                inserted_count = result[0].get('inserted_count', len(assets_data))
            
            return {
                "insertedCount": inserted_count,
                "uploadedAt": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in bulk_upload_assets service: {str(e)}")
            raise

    async def get_location_asset_count(self) -> List[LocationAssetCount]:
        try:
            location_data = await self.asset_data_layer.get_location_asset_count()
        
            result = []
            for item in location_data:
                result.append(LocationAssetCount(
                    location=item.get('location', 'Unknown'),
                    assetCount=item.get('assetCount', 0)
                ))
        
            logger.info(f"Processed {len(result)} locations with asset counts")
            return result
        
        except Exception as e:
            logger.error(f"Error in get_location_asset_count service: {str(e)}")
            raise
    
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