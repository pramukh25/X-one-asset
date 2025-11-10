from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import date

class InventoryAsset(BaseModel):
    id: int
    makeModel: str = Field(alias="make_model")
    configuration: Optional[str] = None
    serialNumber: str = Field(alias="serial_number")
    location: str
    purchaseDate: Optional[date] = Field(None, alias="purchase_date")
    warrantyStart: Optional[date] = Field(None, alias="warranty_start")
    warrantyEnd: Optional[date] = Field(None, alias="warranty_end")
    isCommissioned: bool = Field(False, alias="is_commissioned")
    

    class Config:
        populate_by_name = True
        from_attributes = True

class InventoryDeviceType(BaseModel):
    deviceType: str = Field(alias="device_type")
    assets: List[InventoryAsset]

    class Config:
        populate_by_name = True

class InventoryFilter(BaseModel):
    assetType: Optional[str] = None

class InventoryCreate(BaseModel):
    assetType: str = Field(..., min_length=1, description="Asset type")
    makeModel: str = Field(..., min_length=1, description="Make and model")
    configuration: Optional[str] = None
    serialNumber: str = Field(..., min_length=1, description="Serial number")
    location: str = Field(..., min_length=1, description="Location")
    purchaseDate: Optional[date] = None
    warrantyStart: Optional[date] = None
    warrantyEnd: Optional[date] = None
    isCommissioned: Optional[bool] = False

class InventoryDownloadRequest(BaseModel):
    assetType: Optional[str] = None
    serialNumber: Optional[str] = None
    location: Optional[str] = None
    isCommissioned: Optional[int] = None
    recipientEmail: str

class InventoryResponse(BaseModel):
    success: bool
    message: str
    data: List[InventoryDeviceType]

class AssetSuggestion(BaseModel):
    id: int
    assetType: str = Field(alias="asset_type")
    makeModel: str = Field(alias="make_model")
    configuration: Optional[str] = None
    serialNumber: str = Field(alias="serial_number")
    location: str
    purchaseDate: Optional[date] = Field(None, alias="purchase_date")
    warrantyStart: Optional[date] = Field(None, alias="warranty_start")
    warrantyEnd: Optional[date] = Field(None, alias="warranty_end")
    isCommissioned: bool = Field(False, alias="is_commissioned")
    
    class Config:
        populate_by_name = True
        from_attributes = True

class UpdateCommissionStatusRequest(BaseModel):
    serialNumber: str = Field(..., min_length=1, description="Serial number of the asset")
    isCommissioned: bool = Field(..., description="Commission status (true/false)")
    
    class Config:
        populate_by_name = True

class UpdateCommissionStatusResponse(BaseModel):
    serialNumber: str
    isCommissioned: bool
    message: str
    
    class Config:
        populate_by_name = True

class DeleteInventoryAssetResponse(BaseModel):
    serialNumber: str
    assetType: str
    message: str
    
    class Config:
        populate_by_name = True