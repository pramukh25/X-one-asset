import logging
from typing import List, Optional, Dict, Any
from app.data.asset import AssetDataLayer
from app.models.asset import AssetRead, AssetFilter
from app.models.asset import AssetCreate
from app.models.asset import AssetDelete
from app.models.asset import AssetUpdate
from app.utils.csv_generator import generate_csv_from_assets, csv_to_base64
from app.utils.graph_client import graph_client
from datetime import datetime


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
            
            email_body = f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2 style="color: #17a2b8;">Asset Export Report</h2>
                <div style="background-color: #d1ecf1; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #17a2b8;">
                    <p><strong>Total Records:</strong> {len(assets_data)}</p>
                    <p><strong>Export Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                <p>Please find attached the requested asset data export from Arche-ITSM system.</p>
                <hr>
                <p style="font-size: 12px; color: #666;">This is an automated export from Arche-ITSM.</p>
            </div>
            """
            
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