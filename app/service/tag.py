import logging
from typing import Dict, Any
from datetime import datetime
from app.data.tag import TagDataLayer
from app.models.tag import SelfTagRequest
from app.utils.graph_client import graph_client
from app.utils.helpers import render_template, generate_tag_token
from app.config import settings

logger = logging.getLogger(__name__)


class TagService:
    def __init__(self, db):
        self.db = db
        self.tag_data_layer = TagDataLayer(db)
    
    async def create_self_tag_request(self, tag_request: SelfTagRequest):
        """
        Create a self-tag request and send notification email to IT team
        """
        try:
            # Convert Pydantic model to dict
            tag_dict = tag_request.dict(exclude_unset=True, by_alias=False)
            
            # Insert into database with is_tagged=0
            result = await self.tag_data_layer.create_tag_request(tag_dict)
            
            # Determine which IT email to use based on location
            location = tag_dict.get('location', '').lower()
            if 'bangalore' in location or 'bengaluru' in location:
                it_email = settings.it_email_bangalore
            else:
                it_email = settings.it_email_other
            
            # Generate unique token for approve/reject links
            employee_code = tag_dict.get('employeeCode', 'unknown')
            serial_number = tag_dict.get('serialNumber', 'unknown')
            token = generate_tag_token(employee_code, serial_number)
            
            # Build approval/rejection URLs
            base_url = f"http://{settings.host}:{settings.port}/api/v1/itsm"
            approve_url = f"{base_url}/tag/approve?token={token}&employeeCode={employee_code}&serialNumber={serial_number}"
            reject_url = f"{base_url}/tag/reject?token={token}&employeeCode={employee_code}&serialNumber={serial_number}"
            
            # Prepare email template data
            email_data = {
                'employee_code': tag_dict.get('employeeCode'),
                'serial_number': tag_dict.get('serialNumber'),
                'username': tag_dict.get('username'),
                'mail_id': tag_dict.get('mailId'),
                'mobile_number': tag_dict.get('mobileNumber'),
                'asset_type': tag_dict.get('assetType'),
                'model_number': tag_dict.get('modelNumber'),
                'configuration': tag_dict.get('configuration'),
                'location': tag_dict.get('location'),
                'designation': tag_dict.get('designation'),
                'division': tag_dict.get('division'),
                'department': tag_dict.get('department'),
                'date_of_issue': tag_dict.get('dateOfIssue'),
                'purchase_date': tag_dict.get('purchaseDate'),
                'warranty_start': tag_dict.get('warrantyStart'),
                'warranty_end': tag_dict.get('warrantyEnd'),
                'reporting_to': tag_dict.get('reportingTo'),
                'divisional_head': tag_dict.get('divisionalHead'),
                'old_asset_id': tag_dict.get('oldAssetId'),
                'new_asset_id': tag_dict.get('newAssetId'),
                'approve_url': approve_url,
                'reject_url': reject_url
            }
            
            # Render email template
            email_body = render_template('tag_request_notification.html', email_data)
            
            # Send email to IT team
            email_result = await graph_client.send_email(
                to_email=it_email,
                subject="🏷️ New Asset Self-Tagging Request - Action Required",
                body_html=email_body,
                attachments=None
            )
            
            if not email_result.get("success"):
                logger.warning(f"Email sending failed but request was saved: {email_result.get('error')}")
            
            logger.info(f"Self-tag request created and notification sent to {it_email}")
            
            return {
                'employee_code': employee_code,
                'serial_number': serial_number,
                'notification_sent_to': it_email,
                'location': tag_dict.get('location')
            }
            
        except Exception as e:
            logger.error(f"Error in create_self_tag_request service: {str(e)}")
            raise
    
    async def approve_tag_request(self, employee_code: str, serial_number: str):
        """
        Approve tag request: Check inventory, set is_tagged=1, remove from inventory, decrement count
        """
        try:
            # Get request details before approval
            tag_details = await self.tag_data_layer.get_tag_request(employee_code, serial_number)
            
            if not tag_details:
                raise ValueError("Tag request not found")
            
            # Get inventory details (to get asset_type for count decrement)
            inventory_details = await self.tag_data_layer.get_inventory_details(serial_number)
            
            if not inventory_details:
                raise ValueError(f"Serial number '{serial_number}' not found in inventory. Cannot approve tag request.")
            
            asset_type = inventory_details.get('asset_type')
            
            # Approve the request (set is_tagged=1)
            await self.tag_data_layer.approve_tag_request(employee_code, serial_number)
            
            # Delete from inventory
            await self.tag_data_layer.delete_from_inventory(serial_number)
            
            # Decrement count
            if asset_type:
                await self.tag_data_layer.decrement_asset_count(asset_type)
            
            # Send approval confirmation email to user
            user_email = tag_details.get('mail_id')
            if user_email:
                email_data = {
                    'username': tag_details.get('username') or 'User',
                    'employee_code': employee_code,
                    'serial_number': serial_number,
                    'asset_type': tag_details.get('asset_type'),
                    'model_number': tag_details.get('model_number'),
                    'approval_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                email_body = render_template('tag_approval_confirmation.html', email_data)
                
                await graph_client.send_email(
                    to_email=user_email,
                    subject="✅ Asset Tagging Request Approved",
                    body_html=email_body,
                    attachments=None
                )
                
            logger.info(f"Tag request approved, inventory removed, count decremented for {employee_code}/{serial_number}")
            return {'success': True, 'employee_code': employee_code, 'serial_number': serial_number}
            
        except Exception as e:
            logger.error(f"Error in approve_tag_request service: {str(e)}")
            raise
    
    async def reject_tag_request(self, employee_code: str, serial_number: str):
        """
        Reject tag request: delete entry and send rejection email
        """
        try:
            # Get request details before rejection
            tag_details = await self.tag_data_layer.get_tag_request(employee_code, serial_number)
            
            if not tag_details:
                raise ValueError("Tag request not found")
            
            # Determine IT email for this location
            location = tag_details.get('location', '').lower()
            if 'bangalore' in location or 'bengaluru' in location:
                it_email = settings.it_email_bangalore
            else:
                it_email = settings.it_email_other
            
            # Reject the request (deletes from database)
            await self.tag_data_layer.reject_tag_request(employee_code, serial_number)
            
            # Send rejection notification email to user
            user_email = tag_details.get('mail_id')
            if user_email:
                email_data = {
                    'username': tag_details.get('username') or 'User',
                    'employee_code': employee_code,
                    'serial_number': serial_number,
                    'asset_type': tag_details.get('asset_type'),
                    'model_number': tag_details.get('model_number'),
                    'rejection_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'it_email': it_email
                }
                
                email_body = render_template('tag_rejection_notification.html', email_data)
                
                await graph_client.send_email(
                    to_email=user_email,
                    subject="❌ Asset Tagging Request Rejected",
                    body_html=email_body,
                    attachments=None
                )
                
            logger.info(f"Tag request rejected and notification sent for {employee_code}/{serial_number}")
            return {'success': True, 'employee_code': employee_code, 'serial_number': serial_number}
            
        except Exception as e:
            logger.error(f"Error in reject_tag_request service: {str(e)}")
            raise
