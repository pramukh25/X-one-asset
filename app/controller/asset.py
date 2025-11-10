import logging
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from typing import List, Union
from app.service.asset import AssetService
from app.models.asset import AssetDownloadRequest, AssetRead, AssetFilter, AssetResponse, AssetErrorResponse, AssetCreate
from app.utils.helpers import api_response
from app.models.asset import AssetDelete
from app.models.asset import AssetUpdate
from app.utils.graph_client import graph_client
from app.utils.csv_generator import generate_csv_from_assets, csv_to_base64

logger = logging.getLogger(__name__)


class AssetController:
    def __init__(self, db):
        self.db = db
        self.asset_service = AssetService(db)
    
    async def get_assets(
        self, 
        filters: AssetFilter = None
    ) -> Union[AssetResponse, AssetErrorResponse]:
    
        try:
            logger.info(f"Getting assets with filters: {filters}")
            assets = await self.asset_service.get_assets(filters=filters)
            
            if not filters:
                message = "All assets retrieved successfully"
            elif filters.employeeCode:
                message = f"Assets retrieved for employee code: {filters.employeeCode}"
            elif any(getattr(filters, field) for field in filters.__fields__ if hasattr(filters, field)):
                active_filters = [field for field in filters.__fields__ 
                                if hasattr(filters, field) and getattr(filters, field)]
                message = f"Assets retrieved with filters: {', '.join(active_filters)}"
            else:
                message = "All assets retrieved successfully"
            
            logger.info(f"Successfully retrieved {len(assets)} assets")
            return api_response(
                success=True,
                message=message,
                data=assets,
                status_code=200
            )
            
        except ValueError as e:
            logger.error(f"Validation error in asset controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=api_response(
                    success=False,
                    message="Validation error",
                    error={"code": "VALIDATION_ERROR"},
                    status_code=400
                )
            )
            
        except Exception as e:
            logger.error(f"Error in asset controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while retrieving assets",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )
    
    async def create_asset(self, assets: Union[AssetCreate, List[AssetCreate]]):
        """
        Create single or multiple assets from inventory.
        Validates each serial number against inventory and decrements counts.
        """
        try:
            is_batch = isinstance(assets, list)
            
            if is_batch:
                if len(assets) == 0:
                    return JSONResponse(
                        status_code=400,
                        content=api_response(
                            success=False,
                            message="Asset list cannot be empty",
                            error={"code": "EMPTY_LIST"},
                            status_code=400
                        )
                    )
                
                logger.info(f"Processing batch creation of {len(assets)} assets")
                results = await self.asset_service.create_assets_batch(assets)
                
                successful_count = len(results['successful'])
                failed_count = len(results['failed'])
                
                if successful_count > 0 and failed_count == 0:
                    return api_response(
                        success=True,
                        message=f"Successfully commissioned {successful_count} asset(s) from inventory",
                        data={
                            'successful': results['successful'],
                            'summary': {
                                'total': len(assets),
                                'successful': successful_count,
                                'failed': failed_count
                            }
                        },
                        status_code=200
                    )
                elif successful_count > 0 and failed_count > 0:
                    return JSONResponse(
                        status_code=200,  
                        content=api_response(
                            success=True,
                            message=f"Partially completed: {successful_count} succeeded, {failed_count} failed",
                            data={
                                'successful': results['successful'],
                                'failed': results['failed'],
                                'summary': {
                                    'total': len(assets),
                                    'successful': successful_count,
                                    'failed': failed_count
                                }
                            },
                            status_code=200
                        )
                    )
                else:
                    return JSONResponse(
                        status_code=400,
                        content=api_response(
                            success=False,
                            message=f"All {failed_count} asset(s) failed to commission",
                            error={
                                "code": "BATCH_FAILED",
                                "failed": results['failed'],
                                'summary': {
                                    'total': len(assets),
                                    'successful': successful_count,
                                    'failed': failed_count
                                }
                            },
                            status_code=400
                        )
                    )
            else:
                logger.info(f"Processing single asset creation: {assets.serialNumber}")
                result = await self.asset_service.create_asset(assets)
                return api_response(
                    success=True,
                    message="Asset commissioned from inventory successfully",
                    data=result,
                    status_code=200
                )
                
        except ValueError as ve:
            logger.error(f"Validation error in create_asset: {str(ve)}")
            return JSONResponse(
                status_code=400,
                content=api_response(
                    success=False,
                    message=str(ve),
                    error={"code": "SERIAL_NOT_FOUND"},
                    status_code=400
                )
            )
        except Exception as e:
            logger.error(f"Error in create_asset: {str(e)}")
            return JSONResponse(
                status_code=500,
                content=api_response(
                    success=False,
                    message="Internal server error occurred while creating asset",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )
    
    async def delete_asset(self, asset: AssetDelete):
        try:
            result = await self.asset_service.delete_asset(asset)
            return api_response(
                success=True,
                message="Asset deleted and moved to inventory successfully",
                data=result,
                status_code=200
            )
        except ValueError as ve:
            logger.warning(f"Asset not found: {str(ve)}")
            return JSONResponse(
                status_code=404,
                content={
                    "message": str(ve),
                    "status": 400
                }
            )
        except Exception as e:
            logger.error(f"Error in delete_asset: {str(e)}")
            return JSONResponse(
                status_code=500,
                content={
                    "message": "Internal server error occurred while deleting asset",
                    "status": 500
                }
            )
        
    async def update_asset(self, asset: AssetUpdate):
        try:
            result = await self.asset_service.update_asset(asset)
            return api_response(
                success=True,
                message="Asset updated successfully",
                data=asset.dict(exclude_unset=True),
                status_code=200
            )
        except Exception as e:
            logger.error(f"Error in update_asset: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while updating asset",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )
    
    async def download_assets(self, request: AssetDownloadRequest):
        try:
            result = await self.asset_service.download_assets(
                filters=request.filters,
                recipient_email=request.recipientEmail
            )
            return api_response(
                success=True,
                message=f"Tagged Assets data exported and sent to {request.recipientEmail}",
                data=result,
                status_code=200
            )
        except Exception as e:
            logger.error(f"Error in download_assets: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Failed to export and send asset data",
                    error={"code": "EXPORT_ERROR"},
                    status_code=500
                )
            )
    
    async def initiate_bulk_upload(self, user_email: str):
        try:
            result = await self.asset_service.initiate_bulk_upload(user_email)
            return api_response(
                success=True,
                message="Bulk upload initiated. Check your email for the upload form link.",
                data=result,
                status_code=200
            )
        except Exception as e:
            logger.error(f"Error in initiate_bulk_upload: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Failed to initiate bulk upload",
                    error={"code": "BULK_UPLOAD_INIT_ERROR"},
                    status_code=500
                )
            )
    
    async def bulk_upload_assets(self, assets: List):
        try:
            result = await self.asset_service.bulk_upload_assets(assets)
            return api_response(
                success=True,
                message=f"Successfully uploaded {result['insertedCount']} assets",
                data=result,
                status_code=200
            )
        except Exception as e:
            logger.error(f"Error in bulk_upload_assets: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Failed to upload assets",
                    error={"code": "BULK_UPLOAD_ERROR"},
                    status_code=500
                )
            )
        
    async def get_location_asset_count(self):
        try:
            location_data = await self.asset_service.get_location_asset_count()
        
            return api_response(
                success=True,
                message="Location-wise asset count retrieved successfully",
                data=[item.dict() for item in location_data],
                status_code=200
            )
        
        except Exception as e:
            logger.error(f"Error in get_location_asset_count controller: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=api_response(
                    success=False,
                    message="Internal server error occurred while fetching location asset count",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )