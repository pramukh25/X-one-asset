from typing import Optional, List, Dict, Any, Union
from app.data.inventory import InventoryDataLayer
from app.models.inventory import (
    InventoryFilter, 
    InventoryDeviceType, 
    InventoryAsset, 
    AssetSuggestion,
    UpdateCommissionStatusRequest,
    UpdateCommissionStatusResponse,
    DeleteInventoryAssetResponse,
    InventoryDownloadRequest,
    InventoryCreate
)
from app.utils.csv_generator import generate_csv_from_inventory, csv_to_base64
from app.utils.helpers import render_template
from app.utils.graph_client import graph_client
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class InventoryService:
    def __init__(self, db):
        self.inventory_data_layer = InventoryDataLayer(db)

    async def get_inventory(self, filters: Optional[InventoryFilter] = None) -> List[InventoryDeviceType]:
        try:
            asset_type_filter = filters.assetType if filters and filters.assetType else None
            
            inventory_data = await self.inventory_data_layer.get_inventory(asset_type_filter)
            
            grouped_data: Dict[str, List[Dict[str, Any]]] = {}
            
            for item in inventory_data:
                device_type = item.get('asset_type', 'Unknown')
                
                if device_type not in grouped_data:
                    grouped_data[device_type] = []
 
                asset = {
                    'id': item.get('id'),
                    'makeModel': item.get('make_model', ''),
                    'configuration': item.get('configuration', ''),
                    'serialNumber': item.get('serial_number', ''),
                    'location': item.get('location', ''),
                    'purchaseDate': item.get('purchase_date'),
                    'warrantyStart': item.get('warranty_start'),
                    'warrantyEnd': item.get('warranty_end'),
                    'isCommissioned': item.get('is_commissioned',False)
                }
                
                grouped_data[device_type].append(asset)
            
            result = []
            for device_type, assets in grouped_data.items():
                result.append(InventoryDeviceType(
                    deviceType=device_type,
                    assets=[InventoryAsset(**asset) for asset in assets]
                ))
            
            logger.info(f"Processed {len(result)} device types from inventory")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_inventory service: {str(e)}")
            raise

    async def create_inventory(self, inventory: Union[InventoryCreate, List[InventoryCreate]]) -> List[Dict[str, Any]]:
        try:
            inventories = [inventory] if isinstance(inventory, InventoryCreate) else inventory
            
            results = []
            for idx, inv in enumerate(inventories):
                try:
                    inv_dict = inv.dict()
                    result = await self.inventory_data_layer.create_inventory(inv_dict)
                    
                    results.append({
                        'success': True,
                        'serialNumber': inv.serialNumber,
                        'assetType': inv.assetType,
                        'message': 'Inventory item created successfully',
                        'id': result.get('id')
                    })
                    
                except Exception as e:
                    results.append({
                        'success': False,
                        'serialNumber': inv.serialNumber,
                        'assetType': inv.assetType,
                        'message': str(e),
                        'errorCode': 'CREATION_ERROR'
                    })
                    logger.error(f"Error creating inventory item {idx + 1}/{len(inventories)}: {str(e)}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error in create_inventory service: {str(e)}")
            raise

    async def suggest_assets(self, serial_number: str) -> List[AssetSuggestion]:
        try:
            if not serial_number or len(serial_number.strip()) < 1:
                return []
            
            assets = await self.inventory_data_layer.suggest_assets(serial_number.strip())
            
            suggestions = [AssetSuggestion(**asset) for asset in assets]
            
            logger.info(f"Returning {len(suggestions)} asset suggestions for: {serial_number}")
            return suggestions
            
        except Exception as e:
            logger.error(f"Error in suggest_assets service: {str(e)}")
            raise

    async def update_commission_status(self, request: UpdateCommissionStatusRequest) -> UpdateCommissionStatusResponse:
        try:
            result = await self.inventory_data_layer.update_commission_status(
                serial_number=request.serialNumber,
                is_commissioned=request.isCommissioned
            )
            
            response = UpdateCommissionStatusResponse(
                serialNumber=result['serialNumber'],
                isCommissioned=result['isCommissioned'],
                message=result['message']
            )
            
            logger.info(f"Successfully updated commission status for {request.serialNumber}")
            return response
            
        except ValueError as ve:
            logger.warning(f"Asset not found: {str(ve)}")
            raise ve
        except Exception as e:
            logger.error(f"Error in update_commission_status service: {str(e)}")
            raise

    async def delete_inventory_asset(self, serial_number: str) -> DeleteInventoryAssetResponse:
        try:
            result = await self.inventory_data_layer.delete_inventory_asset(serial_number)
            
            response = DeleteInventoryAssetResponse(
                serialNumber=result['serialNumber'],
                assetType=result['assetType'],
                message=result['message']
            )
            
            logger.info(f"Successfully deleted asset: {serial_number}")
            return response
            
        except ValueError as ve:
            logger.warning(f"Asset not found: {str(ve)}")
            raise ve
        except Exception as e:
            logger.error(f"Error in delete_inventory_asset service: {str(e)}")
            raise

    async def download_inventory(self, request: InventoryDownloadRequest):
        try:
            filters = {
                'assetType': request.assetType,
                'serialNumber': request.serialNumber,
                'location': request.location,
                'isCommissioned': request.isCommissioned
            }
            
            filter_params = {k: v for k, v in filters.items() if v is not None and (not isinstance(v, str) or str(v).strip())}
            
            inventory_data = await self.inventory_data_layer.get_inventory_for_export(filter_params)
            
            logger.info(f"Retrieved {len(inventory_data)} inventory records for export")
            if inventory_data and len(inventory_data) > 0:
                logger.info(f"First record keys: {list(inventory_data[0].keys())}")
                logger.info(f"First record sample: {inventory_data[0]}")
            
            csv_content = generate_csv_from_inventory(inventory_data)
            logger.info(f"CSV content length: {len(csv_content)} characters")
            
            csv_base64 = csv_to_base64(csv_content)
            
            attachment = {
                "@odata.type": "#microsoft.graph.fileAttachment",
                "name": "inventory_export.csv",
                "contentBytes": csv_base64,
                "contentType": "text/csv"
            }
            
            email_body = render_template('inventory_download.html', {
                'record_count': len(inventory_data),
                'export_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
            email_result = await graph_client.send_email(
                to_email=request.recipientEmail,
                subject="Inventory Export - Arche-ITSM",
                body_html=email_body,
                attachments=[attachment]
            )
            
            if not email_result.get("success"):
                raise Exception(f"Email sending failed: {email_result.get('error')}")
            
            return {
                "recordCount": len(inventory_data),
                "sentTo": request.recipientEmail,
                "exportedAt": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in download_inventory service: {str(e)}")
            raise