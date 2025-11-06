from typing import Optional, List, Dict, Any
from app.data.inventory import InventoryDataLayer
from app.models.inventory import (
    InventoryFilter, 
    InventoryDeviceType, 
    InventoryAsset, 
    AssetSuggestion,
    UpdateCommissionStatusRequest,
    UpdateCommissionStatusResponse,
    DeleteInventoryAssetResponse
)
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