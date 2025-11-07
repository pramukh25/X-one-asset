from pydantic import BaseModel, Field
from typing import Optional


class SelfTagRequest(BaseModel):
    """Model for self-tagging asset request - UI sends minimal data"""
    # Required from UI
    assetType: str = Field(..., alias="assetType", description="Type of asset (Laptop, Desktop, etc.)")
    modelNumber: str = Field(..., alias="modelNumber", description="Model name/number")
    serialNumber: str = Field(..., alias="serialNumber", description="Serial number to fetch from inventory")
    
    # User data from UI
    employeeCode: Optional[str] = Field(None, alias="employeeCode")
    username: Optional[str] = Field(None, alias="username")
    dateOfIssue: Optional[str] = Field(None, alias="dateOfIssue")
    location: Optional[str] = Field(None, alias="location")
    designation: Optional[str] = Field(None, alias="designation")
    division: Optional[str] = Field(None, alias="division")
    department: Optional[str] = Field(None, alias="department")
    mobileNumber: Optional[str] = Field(None, alias="mobileNumber")
    mailId: Optional[str] = Field(None, alias="mailId")
    reportingTo: Optional[str] = Field(None, alias="reportingTo")
    divisionalHead: Optional[str] = Field(None, alias="divisionalHead")
    
    # Optional fields
    oldAssetId: Optional[str] = Field(None, alias="oldAssetId")
    newAssetId: Optional[str] = Field(None, alias="newAssetId")

    class Config:
        populate_by_name = True


class SelfTagResponse(BaseModel):
    """Response model for self-tag request"""
    success: bool
    message: str
    data: Optional[dict] = None
    status_code: int


class TagApprovalResponse(BaseModel):
    """Response model for approval/rejection"""
    success: bool
    message: str
    status_code: int
