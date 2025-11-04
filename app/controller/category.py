from fastapi import HTTPException, status
from app.service.category import CategoryService
from app.models.category import CreateCategoryRequest
from app.utils.helpers import api_response
import logging

logger = logging.getLogger(__name__)

class CategoryController:
    def __init__(self, db):
        self.category_service = CategoryService(db)

    async def get_asset_type_count(self):
        try:
            category_data = await self.category_service.get_asset_type_count()
            
            return api_response(
                success=True,
                message="Asset type count retrieved successfully",
                data=[item.dict() for item in category_data],
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in get_asset_type_count controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while fetching asset type count",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )

    async def create_asset_type_category(self, request: CreateCategoryRequest):
        try:
            result = await self.category_service.create_asset_type_category(request)
            
            return api_response(
                success=True,
                message="Asset type category created successfully",
                data=result,
                status_code=200
            )
            
        except Exception as e:
            logger.error(f"Error in create_asset_type_category controller: {str(e)}")
            
            if "Duplicate entry" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=api_response(
                        success=False,
                        message="Asset type category already exists",
                        error={"code": "DUPLICATE_CATEGORY"},
                        status_code=409
                    )
                )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while creating category",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )