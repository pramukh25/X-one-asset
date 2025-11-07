from pydantic import BaseModel, Field
from typing import Optional


class SelfTagRequest(BaseModel):
    """Model for self-tagging asset request"""
    employeeCode: Optional[str] = Field(None, alias="employeeCode")
    serialNumber: Optional[str] = Field(None, alias="serialNumber")
    username: Optional[str] = Field(None, alias="username")
    dateOfIssue: Optional[str] = Field(None, alias="dateOfIssue")
    location: Optional[str] = Field(None, alias="location")
    designation: Optional[str] = Field(None, alias="designation")
    division: Optional[str] = Field(None, alias="division")
    department: Optional[str] = Field(None, alias="department")
    mobileNumber: Optional[str] = Field(None, alias="mobileNumber")
    mailId: Optional[str] = Field(None, alias="mailId")
    assetType: Optional[str] = Field(None, alias="assetType")
    oldAssetId: Optional[str] = Field(None, alias="oldAssetId")
    newAssetId: Optional[str] = Field(None, alias="newAssetId")
    purchaseDate: Optional[str] = Field(None, alias="purchaseDate")
    modelNumber: Optional[str] = Field(None, alias="modelNumber")
    configuration: Optional[str] = Field(None, alias="configuration")
    reportingTo: Optional[str] = Field(None, alias="reportingTo")
    divisionalHead: Optional[str] = Field(None, alias="divisionalHead")
    warrantyStart: Optional[str] = Field(None, alias="warrantyStart")
    warrantyEnd: Optional[str] = Field(None, alias="warrantyEnd")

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
