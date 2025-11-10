import logging
from fastapi.responses import JSONResponse, HTMLResponse
from app.service.tag import TagService
from app.models.tag import SelfTagRequest
from app.utils.helpers import api_response
from datetime import datetime

logger = logging.getLogger(__name__)


class TagController:
    def __init__(self, db):
        self.db = db
        self.tag_service = TagService(db)
    
    async def create_self_tag_request(self, tag_request: SelfTagRequest):
        """
        Handle POST /tag/self-tag
        Create a self-tag request and notify IT team
        """
        try:
            result = await self.tag_service.create_self_tag_request(tag_request)
            
            return api_response(
                success=True,
                message=f"Self-tag request submitted successfully. IT team has been notified.",
                data=result,
                status_code=200
            )
            
        except ValueError as ve:
            logger.error(f"Validation error in self-tag request: {str(ve)}")
            return JSONResponse(
                status_code=400,
                content=api_response(
                    success=False,
                    message=str(ve),
                    error={"code": "VALIDATION_ERROR"},
                    status_code=400
                )
            )
        except Exception as e:
            logger.error(f"Error in self-tag request: {str(e)}")
            return JSONResponse(
                status_code=500,
                content=api_response(
                    success=False,
                    message="Internal server error occurred while processing self-tag request",
                    error={"code": "INTERNAL_ERROR"},
                    status_code=500
                )
            )
    
    async def approve_tag_request(self, employee_code: str, serial_number: str):
        """
        Handle GET /tag/approve - Returns HTML page
        No token validation for easier mobile app integration
        """
        try:
            result = await self.tag_service.approve_tag_request(employee_code, serial_number)
            
            # Return success HTML page
            return HTMLResponse(
                content=self._generate_success_page(
                    title="Asset Tagging Request Approved",
                    detail1=f"Serial Number: {serial_number}",
                    detail2=f"Employee Code: {employee_code}",
                    message="The asset has been successfully tagged and removed from inventory. A confirmation email has been sent to the employee."
                ),
                status_code=200
            )
            
        except ValueError as ve:
            logger.error(f"Validation error in approve request: {str(ve)}")
            error_message = str(ve)
            
            if "not found in inventory" in error_message.lower():
                return HTMLResponse(
                    content=self._generate_warning_page(
                        title="Cannot Approve - Serial Not in Inventory",
                        message=f"{error_message}\n\nThe serial number must exist in inventory before approval. Please add it to inventory first, then try approving again."
                    ),
                    status_code=400
                )
            else:
                return HTMLResponse(
                    content=self._generate_error_page(f"Validation Error: {error_message}"),
                    status_code=404
                )
            
        except Exception as e:
            logger.error(f"Error in approve request: {str(e)}")
            return HTMLResponse(
                content=self._generate_error_page(f"An error occurred while approving the request: {str(e)}"),
                status_code=500
            )
    
    async def reject_tag_request(self, employee_code: str, serial_number: str):
        """
        Handle GET /tag/reject - Returns HTML page
        No token validation for easier mobile app integration
        """
        try:
            result = await self.tag_service.reject_tag_request(employee_code, serial_number)
            
            # Return success HTML page
            return HTMLResponse(
                content=self._generate_rejection_success_page(
                    title="Asset Tagging Request Rejected",
                    detail1=f"Serial Number: {serial_number}",
                    detail2=f"Employee Code: {employee_code}",
                    message="The asset tagging request has been rejected. A notification email has been sent to the employee."
                ),
                status_code=200
            )
            
        except ValueError as ve:
            logger.error(f"Validation error in reject request: {str(ve)}")
            return HTMLResponse(
                content=self._generate_error_page(f"Request Not Found: {str(ve)}"),
                status_code=404
            )
            
        except Exception as e:
            logger.error(f"Error in reject request: {str(e)}")
            return HTMLResponse(
                content=self._generate_error_page(f"An error occurred while rejecting the request: {str(e)}"),
                status_code=500
            )
    
    def _generate_success_page(self, title: str, detail1: str, detail2: str, message: str) -> str:
        """Generate HTML for successful approval"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px;
                }}
                .container {{
                    background: white;
                    padding: 50px;
                    border-radius: 15px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    text-align: center;
                    max-width: 600px;
                    width: 100%;
                }}
                .success-icon {{
                    font-size: 80px;
                    margin-bottom: 20px;
                    animation: scaleIn 0.5s ease-in-out;
                }}
                @keyframes scaleIn {{
                    0% {{ transform: scale(0); }}
                    50% {{ transform: scale(1.1); }}
                    100% {{ transform: scale(1); }}
                }}
                h1 {{
                    color: #28a745;
                    margin-bottom: 15px;
                    font-size: 28px;
                }}
                .details {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 25px 0;
                    border-left: 4px solid #28a745;
                }}
                .details p {{
                    margin: 10px 0;
                    color: #333;
                    font-size: 16px;
                }}
                .message {{
                    color: #666;
                    line-height: 1.8;
                    font-size: 16px;
                    margin: 20px 0;
                }}
                .success-badge {{
                    color: #28a745;
                    font-weight: bold;
                    font-size: 18px;
                    margin-top: 25px;
                    padding: 10px;
                    background: #d4edda;
                    border-radius: 5px;
                }}
                .close-btn {{
                    margin-top: 30px;
                    padding: 12px 30px;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    transition: background 0.3s;
                }}
                .close-btn:hover {{
                    background: #5a6268;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="success-icon">✅</div>
                <h1>{title}</h1>
                <div class="details">
                    <p><strong>{detail1}</strong></p>
                    <p><strong>{detail2}</strong></p>
                </div>
                <p class="message">{message}</p>
                <div class="success-badge">✓ Operation Completed Successfully</div>
                <button class="close-btn" onclick="window.close()">Close Window</button>
            </div>
        </body>
        </html>
        """
    
    def _generate_rejection_success_page(self, title: str, detail1: str, detail2: str, message: str) -> str:
        """Generate HTML for successful rejection"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
                    padding: 20px;
                }}
                .container {{
                    background: white;
                    padding: 50px;
                    border-radius: 15px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    text-align: center;
                    max-width: 600px;
                    width: 100%;
                }}
                .reject-icon {{
                    font-size: 80px;
                    margin-bottom: 20px;
                    animation: scaleIn 0.5s ease-in-out;
                }}
                @keyframes scaleIn {{
                    0% {{ transform: scale(0); }}
                    50% {{ transform: scale(1.1); }}
                    100% {{ transform: scale(1); }}
                }}
                h1 {{
                    color: #dc3545;
                    margin-bottom: 15px;
                    font-size: 28px;
                }}
                .details {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 25px 0;
                    border-left: 4px solid #dc3545;
                }}
                .details p {{
                    margin: 10px 0;
                    color: #333;
                    font-size: 16px;
                }}
                .message {{
                    color: #666;
                    line-height: 1.8;
                    font-size: 16px;
                    margin: 20px 0;
                }}
                .reject-badge {{
                    color: #dc3545;
                    font-weight: bold;
                    font-size: 18px;
                    margin-top: 25px;
                    padding: 10px;
                    background: #f8d7da;
                    border-radius: 5px;
                }}
                .close-btn {{
                    margin-top: 30px;
                    padding: 12px 30px;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    transition: background 0.3s;
                }}
                .close-btn:hover {{
                    background: #5a6268;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="reject-icon">🚫</div>
                <h1>{title}</h1>
                <div class="details">
                    <p><strong>{detail1}</strong></p>
                    <p><strong>{detail2}</strong></p>
                </div>
                <p class="message">{message}</p>
                <div class="reject-badge">✗ Request Deleted</div>
                <button class="close-btn" onclick="window.close()">Close Window</button>
            </div>
        </body>
        </html>
        """
    
    def _generate_warning_page(self, title: str, message: str) -> str:
        """Generate HTML for warning/validation errors"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{title}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                    padding: 20px;
                }}
                .container {{
                    background: white;
                    padding: 50px;
                    border-radius: 15px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    text-align: center;
                    max-width: 600px;
                    width: 100%;
                }}
                .warning-icon {{
                    font-size: 80px;
                    margin-bottom: 20px;
                }}
                h1 {{
                    color: #ff6b6b;
                    margin-bottom: 15px;
                    font-size: 26px;
                }}
                .error-box {{
                    background: #fff3cd;
                    border-left: 4px solid #ffc107;
                    padding: 20px;
                    margin: 25px 0;
                    text-align: left;
                    border-radius: 5px;
                }}
                .error-box p {{
                    color: #856404;
                    line-height: 1.8;
                    margin: 10px 0;
                    font-size: 15px;
                    white-space: pre-line;
                }}
                .close-btn {{
                    margin-top: 30px;
                    padding: 12px 30px;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    transition: background 0.3s;
                }}
                .close-btn:hover {{
                    background: #5a6268;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="warning-icon">⚠️</div>
                <h1>{title}</h1>
                <div class="error-box">
                    <p>{message}</p>
                </div>
                <button class="close-btn" onclick="window.close()">Close Window</button>
            </div>
        </body>
        </html>
        """
    
    def _generate_error_page(self, error_message: str) -> str:
        """Generate HTML for errors"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Error</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                    padding: 20px;
                }}
                .container {{
                    background: white;
                    padding: 50px;
                    border-radius: 15px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    text-align: center;
                    max-width: 600px;
                    width: 100%;
                }}
                .error-icon {{
                    font-size: 80px;
                    margin-bottom: 20px;
                }}
                h1 {{
                    color: #dc3545;
                    margin-bottom: 15px;
                    font-size: 28px;
                }}
                .error-message {{
                    color: #666;
                    line-height: 1.8;
                    font-size: 16px;
                    margin: 20px 0;
                    padding: 20px;
                    background: #f8d7da;
                    border-radius: 8px;
                    border-left: 4px solid #dc3545;
                }}
                .help-text {{
                    color: #888;
                    font-size: 14px;
                    margin-top: 20px;
                }}
                .close-btn {{
                    margin-top: 30px;
                    padding: 12px 30px;
                    background: #6c757d;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    transition: background 0.3s;
                }}
                .close-btn:hover {{
                    background: #5a6268;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="error-icon">❌</div>
                <h1>Operation Failed</h1>
                <div class="error-message">
                    {error_message}
                </div>
                <p class="help-text">The request may have already been processed or does not exist.</p>
                <button class="close-btn" onclick="window.close()">Close Window</button>
            </div>
        </body>
        </html>
        """


    async def approve_tag_request_v1(self, employee_code: str, serial_number: str):
        """
        Approve tag request - Returns JSON for mobile apps
        No token validation for easier mobile app integration
        """
        try:
            result = await self.tag_service.approve_tag_request(employee_code, serial_number)
            
            return api_response(
                success=True,
                message="Asset tagging request approved successfully",
                data={
                    "employeeCode": employee_code,
                    "serialNumber": serial_number,
                    "assetType": result.get("assetType"),
                    "approvedAt": datetime.now().isoformat(),
                    "isTagged": True,
                    "inventoryUpdated": True,
                    "emailSent": True
                },
                status_code=200
            )
            
        except ValueError as ve:
            logger.error(f"Validation error in approve request v1: {str(ve)}")
            return JSONResponse(
                status_code=404,
                content=api_response(
                    success=False,
                    message=str(ve),
                    error={"code": "REQUEST_NOT_FOUND"},
                    status_code=404
                )
            )
            
        except Exception as e:
            logger.error(f"Error in approve request v1: {str(e)}")
            return JSONResponse(
                status_code=500,
                content=api_response(
                    success=False,
                    message="Failed to approve asset tagging request",
                    error={"code": "INTERNAL_ERROR", "message": str(e)},
                    status_code=500
                )
            )

    async def reject_tag_request_v1(self, employee_code: str, serial_number: str):
        """
        Reject tag request - Returns JSON for mobile apps
        No token validation for easier mobile app integration
        """
        try:
            result = await self.tag_service.reject_tag_request(employee_code, serial_number)
            
            return api_response(
                success=True,
                message="Asset tagging request rejected successfully",
                data={
                    "employeeCode": employee_code,
                    "serialNumber": serial_number,
                    "rejectedAt": datetime.now().isoformat(),
                    "assetDeleted": True,
                    "emailSent": True
                },
                status_code=200
            )
            
        except ValueError as ve:
            logger.error(f"Validation error in reject request v1: {str(ve)}")
            return JSONResponse(
                status_code=404,
                content=api_response(
                    success=False,
                    message=str(ve),
                    error={"code": "REQUEST_NOT_FOUND"},
                    status_code=404
                )
            )
            
        except Exception as e:
            logger.error(f"Error in reject request v1: {str(e)}")
            return JSONResponse(
                status_code=500,
                content=api_response(
                    success=False,
                    message="Failed to reject asset tagging request",
                    error={"code": "INTERNAL_ERROR", "message": str(e)},
                    status_code=500
                )
            )
