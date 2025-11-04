from typing import Optional
from pydantic import BaseModel, Field

class AssetTypeCount(BaseModel):
    assetType: str
    assetCount: int

class CreateCategoryRequest(BaseModel):
    assetType: str = Field(..., min_length=1, max_length=225)
    assetCount: Optional[int] = Field(default=0, ge=0)

class CreateCategoryResponse(BaseModel):
    success: bool
    message: str
    data: dict

class AssetTypeCountResponse(BaseModel):
    success: bool
    message: str
    data: list