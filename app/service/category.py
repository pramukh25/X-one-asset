from typing import List
from app.data.category import CategoryDataLayer
from app.models.category import AssetTypeCount, CreateCategoryRequest
import logging

logger = logging.getLogger(__name__)

class CategoryService:
    def __init__(self, db):
        self.category_data_layer = CategoryDataLayer(db)

    async def get_asset_type_count(self) -> List[AssetTypeCount]:
        try:
            category_data = await self.category_data_layer.get_asset_type_count()
            
            result = []
            for item in category_data:
                result.append(AssetTypeCount(
                    assetType=item.get('assetType', ''),
                    assetCount=item.get('assetCount', 0)
                ))
            
            logger.info(f"Processed {len(result)} asset type counts")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_asset_type_count service: {str(e)}")
            raise

    async def create_asset_type_category(self, request: CreateCategoryRequest) -> dict:
        try:
            asset_count = request.assetCount if request.assetCount is not None else 0
            
            result = await self.category_data_layer.create_asset_type_category(
                asset_type=request.assetType,
                asset_count=asset_count
            )
            
            return {
                'assetType': result.get('assetType'),
                'assetCount': result.get('assetCount'),
                'message': result.get('message', 'Category created successfully')
            }
            
        except ValueError as ve:
            logger.warning(f"Duplicate category creation attempt: {str(ve)}")
            raise ve
        except Exception as e:
            logger.error(f"Error in create_asset_type_category service: {str(e)}")
            raise