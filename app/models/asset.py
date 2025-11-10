from datetime import datetime
from typing import Optional, List, Union
from pydantic import BaseModel, Field, EmailStr, RootModel



class AssetBase(BaseModel):
    """Base asset model with common fields in camelCase."""
    employeeCode: Optional[str] = Field(None, description="Employee code")
    serialNumber: Optional[str] = Field(None, description="Serial number of the asset")
    username: Optional[str] = Field(None, description="Username of the employee")
    dateOfIssue: Optional[str] = Field(None, description="Date when asset was issued")
    location: Optional[str] = Field(None, description="Location of the asset")
    designation: Optional[str] = Field(None, description="Employee designation")
    division: Optional[str] = Field(None, description="Employee division")
    department: Optional[str] = Field(None, description="Employee department")
    mobileNumber: Optional[str] = Field(None, description="Employee mobile number")
    mailId: Optional[str] = Field(None, description="Employee email ID")
    assetType: Optional[str] = Field(None, description="Type of asset")
    oldAssetId: Optional[str] = Field(None, description="Old asset ID")
    newAssetId: Optional[str] = Field(None, description="New asset ID")
    purchaseDate: Optional[str] = Field(None, description="Date of purchase")
    modelNumber: Optional[str] = Field(None, description="Model number of the asset")
    configuration: Optional[str] = Field(None, description="Asset configuration details")
    reportingTo: Optional[str] = Field(None, description="Reporting manager")
    divisionalHead: Optional[str] = Field(None, description="Divisional head")
    warrantyStart: Optional[str] = Field(None, description="Warranty start date")
    warrantyEnd: Optional[str] = Field(None, description="Warranty end date")
    isTagged: Optional[int] = None


class AssetFilter(BaseModel):
    """Model for filtering assets with camelCase."""
    employeeCode: Optional[str] = Field(None, description="Filter by employee code")
    serialNumber: Optional[str] = Field(None, description="Filter by serial number")
    username: Optional[str] = Field(None, description="Filter by username")
    location: Optional[str] = Field(None, description="Filter by location")
    designation: Optional[str] = Field(None, description="Filter by designation")
    division: Optional[str] = Field(None, description="Filter by division")
    department: Optional[str] = Field(None, description="Filter by department")
    assetType: Optional[str] = Field(None, description="Filter by asset type")
    modelNumber: Optional[str] = Field(None, description="Filter by model number")
    isTagged: Optional[int] = Field(None, description="Filter by tag status (0=untagged, 1=tagged)")


class AssetRead(AssetBase):
    """Model for reading asset data."""
    pass


class AssetResponse(BaseModel):
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    data: Optional[list[AssetRead]] = Field(None, description="Asset data")
    statusCode: int = Field(..., description="HTTP status code")


class AssetSingleResponse(BaseModel):
    success: bool = Field(..., description="Operation success status")
    message: str = Field(..., description="Response message")
    data: Optional[AssetRead] = Field(None, description="Single asset data")
    statusCode: int = Field(..., description="HTTP status code")


class AssetErrorResponse(BaseModel):
    success: bool = Field(False, description="Operation success status")
    message: str = Field(..., description="Error message")
    error: Optional[dict] = Field(None, description="Error details")
    statusCode: int = Field(..., description="HTTP status code")

class AssetCreate(BaseModel):
    employeeCode: Optional[str] = None
    serialNumber: Optional[str] = None
    username: Optional[str] = None
    dateOfIssue: Optional[str] = None
    location: Optional[str] = None
    designation: Optional[str] = None
    division: Optional[str] = None
    department: Optional[str] = None
    mobileNumber: Optional[str] = None
    mailId: Optional[str] = None
    assetType: Optional[str] = None
    oldAssetId: Optional[str] = None
    newAssetId: Optional[str] = None
    purchaseDate: Optional[str] = None
    modelNumber: Optional[str] = None
    configuration: Optional[str] = None
    reportingTo: Optional[str] = None
    divisionalHead: Optional[str] = None
    warrantyStart: Optional[str] = None
    warrantyEnd: Optional[str] = None


class AssetCreateRequest(RootModel):
    """Accepts either a single asset or a list of assets"""
    root: Union[AssetCreate, List[AssetCreate]]


class AssetCreateResponse(BaseModel):
    """Response for asset creation with detailed results"""
    success: bool = Field(..., description="Overall operation success")
    message: str = Field(..., description="Operation message")
    data: Optional[Union[dict, List[dict]]] = Field(None, description="Created asset(s) data")
    errors: Optional[List[dict]] = Field(None, description="List of errors if any failed")
    status_code: int = Field(..., description="HTTP status code")

class AssetDelete(BaseModel):
    """Model for deleting asset - requires only serial number"""
    serialNumber: str = Field(..., description="Serial number of the asset to delete")

class AssetUpdate(BaseModel):
    employeeCode: str
    assetType: str
    serialNumber: Optional[str] = None
    username: Optional[str] = None
    dateOfIssue: Optional[str] = None
    location: Optional[str] = None
    designation: Optional[str] = None
    division: Optional[str] = None
    department: Optional[str] = None
    mobileNumber: Optional[str] = None
    mailId: Optional[str] = None
    oldAssetId: Optional[str] = None
    newAssetId: Optional[str] = None
    purchaseDate: Optional[str] = None
    modelNumber: Optional[str] = None
    configuration: Optional[str] = None
    reportingTo: Optional[str] = None
    divisionalHead: Optional[str] = None
    warrantyStart: Optional[str] = None
    warrantyEnd: Optional[str] = None

class AssetDownloadRequest(BaseModel):
    filters: Optional[AssetFilter] = None
    recipientEmail: str

class BulkUploadInitiateRequest(BaseModel):
    userEmail: str

class BulkUploadSubmitRequest(BaseModel):
    requestId: str
    assets: List[AssetCreate]

class LocationAssetCount(BaseModel):
    location: str
    assetCount: int

class LocationAssetCountResponse(BaseModel):
    success: bool
    message: str
    data: List[LocationAssetCount]