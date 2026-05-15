from pydantic import BaseModel


class AzureUserResponse(BaseModel):
    employeeCode: str
    username: str
    location: str = ""
    designation: str = ""
    division: str = ""
    department: str = ""
    mobileNumber: str = ""
    emailId: str
    divisionalHead: str = ""
    reportingManager: str = ""
    reportingManagerEmail: str = ""    
