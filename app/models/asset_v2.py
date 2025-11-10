from typing import Optional, List
from pydantic import BaseModel, Field

class AssetDetail(BaseModel):
    assetType: str
    oldAssetId: Optional[str] = None
    newAssetId: Optional[str] = None
    purchaseDate: Optional[str] = None
    modelNumber: Optional[str] = None
    configuration: Optional[str] = None
    reportingTo: Optional[str] = None
    divisionalHead: Optional[str] = None
    warrantyStart: Optional[str] = None
    warrantyEnd: Optional[str] = None
    dateOfIssue: Optional[str] = None
    serialNumber: Optional[str] = None
    isTagged: Optional[int] = None

class EmployeeAssets(BaseModel):
    employeeCode: str
    username: Optional[str] = None
    location: Optional[str] = None
    designation: Optional[str] = None
    division: Optional[str] = None
    department: Optional[str] = None
    mobileNumber: Optional[str] = None
    mailId: Optional[str] = None
    assets: List[AssetDetail]

class AssetV2Filter(BaseModel):
    employeeCode: Optional[str] = None
    location: Optional[str] = None

class AssetV2Response(BaseModel):
    success: bool
    message: str
    data: List[EmployeeAssets]