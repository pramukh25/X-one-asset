import logging
import aiomysql
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger(__name__)


class TagDataLayer:
    def __init__(self, db):
        self.db = db
    
    async def create_tag_request(self, tag_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Insert self-tag request into assets table with is_tagged=0
        """
        try:
            query = """
                INSERT INTO asset_register.assets (
                    Employee_Code, serial_number, username, date_of_issue, location,
                    designation, division, department, mobile_number, mail_id,
                    asset_type, old_asset_id, new_asset_id, purchase_date, model_number,
                    configuration, reporting_to, divisional_head, warranty_start, warranty_end,
                    is_tagged
                ) VALUES (
                    %(employee_code)s, %(serial_number)s, %(username)s, %(date_of_issue)s, %(location)s,
                    %(designation)s, %(division)s, %(department)s, %(mobile_number)s, %(mail_id)s,
                    %(asset_type)s, %(old_asset_id)s, %(new_asset_id)s, %(purchase_date)s, %(model_number)s,
                    %(configuration)s, %(reporting_to)s, %(divisional_head)s, %(warranty_start)s, %(warranty_end)s,
                    0
                )
            """
            
            params = {
                'employee_code': tag_data.get('employeeCode'),
                'serial_number': tag_data.get('serialNumber'),
                'username': tag_data.get('username'),
                'date_of_issue': tag_data.get('dateOfIssue'),
                'location': tag_data.get('location'),
                'designation': tag_data.get('designation'),
                'division': tag_data.get('division'),
                'department': tag_data.get('department'),
                'mobile_number': tag_data.get('mobileNumber'),
                'mail_id': tag_data.get('mailId'),
                'asset_type': tag_data.get('assetType'),
                'old_asset_id': tag_data.get('oldAssetId'),
                'new_asset_id': tag_data.get('newAssetId'),
                'purchase_date': tag_data.get('purchaseDate'),
                'model_number': tag_data.get('modelNumber'),
                'configuration': tag_data.get('configuration'),
                'reporting_to': tag_data.get('reportingTo'),
                'divisional_head': tag_data.get('divisionalHead'),
                'warranty_start': tag_data.get('warrantyStart'),
                'warranty_end': tag_data.get('warrantyEnd')
            }
            
            async with self.db.cursor() as cursor:
                await cursor.execute(query, params)
                await self.db.commit()
                
            logger.info(f"Tag request created successfully for employee: {tag_data.get('employeeCode')}")
            return {
                'success': True,
                'employee_code': tag_data.get('employeeCode'),
                'serial_number': tag_data.get('serialNumber'),
                'location': tag_data.get('location')
            }
            
        except Exception as e:
            logger.error(f"Error creating tag request: {str(e)}")
            raise
    
    async def approve_tag_request(self, employee_code: str, serial_number: str) -> Dict[str, Any]:
        """
        Approve tag request by setting is_tagged=1
        """
        try:
            query = """
                UPDATE asset_register.assets
                SET is_tagged = 1
                WHERE Employee_Code = %(employee_code)s 
                AND serial_number = %(serial_number)s
                AND is_tagged = 0
            """
            
            params = {
                'employee_code': employee_code,
                'serial_number': serial_number
            }
            
            async with self.db.cursor() as cursor:
                await cursor.execute(query, params)
                rows_affected = cursor.rowcount
                await self.db.commit()
                
            if rows_affected == 0:
                raise ValueError("Tag request not found or already processed")
                
            logger.info(f"Tag request approved for employee: {employee_code}, serial: {serial_number}")
            return {'success': True, 'rows_affected': rows_affected}
            
        except Exception as e:
            logger.error(f"Error approving tag request: {str(e)}")
            raise
    
    async def reject_tag_request(self, employee_code: str, serial_number: str) -> Dict[str, Any]:
        """
        Reject tag request by deleting the entry
        """
        try:
            query = """
                DELETE FROM asset_register.assets
                WHERE Employee_Code = %(employee_code)s 
                AND serial_number = %(serial_number)s
                AND is_tagged = 0
            """
            
            params = {
                'employee_code': employee_code,
                'serial_number': serial_number
            }
            
            async with self.db.cursor() as cursor:
                await cursor.execute(query, params)
                rows_affected = cursor.rowcount
                await self.db.commit()
                
            if rows_affected == 0:
                raise ValueError("Tag request not found or already processed")
                
            logger.info(f"Tag request rejected and deleted for employee: {employee_code}, serial: {serial_number}")
            return {'success': True, 'rows_affected': rows_affected}
            
        except Exception as e:
            logger.error(f"Error rejecting tag request: {str(e)}")
            raise
    
    async def get_tag_request(self, employee_code: str, serial_number: str) -> Optional[Dict[str, Any]]:
        """
        Get tag request details for sending emails
        """
        try:
            query = """
                SELECT 
                    Employee_Code, serial_number, username, date_of_issue, location,
                    designation, division, department, mobile_number, mail_id,
                    asset_type, old_asset_id, new_asset_id, purchase_date, model_number,
                    configuration, reporting_to, divisional_head, warranty_start, warranty_end,
                    is_tagged
                FROM asset_register.assets
                WHERE Employee_Code = %(employee_code)s 
                AND serial_number = %(serial_number)s
                LIMIT 1
            """
            
            params = {
                'employee_code': employee_code,
                'serial_number': serial_number
            }
            
            async with self.db.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(query, params)
                result = await cursor.fetchone()
                
            return result
            
        except Exception as e:
            logger.error(f"Error fetching tag request: {str(e)}")
            raise
    
    async def check_serial_in_inventory(self, serial_number: str) -> bool:
        """
        Check if serial number exists in inventory
        """
        try:
            query = """
                SELECT COUNT(*) as count
                FROM asset_register.inventory_table_dev
                WHERE serial_number = %(serial_number)s
            """
            
            params = {'serial_number': serial_number}
            
            async with self.db.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(query, params)
                result = await cursor.fetchone()
                
            count = result.get('count', 0) if result else 0
            return count > 0
            
        except Exception as e:
            logger.error(f"Error checking inventory for serial number: {str(e)}")
            raise
    
    async def get_inventory_details(self, serial_number: str) -> Optional[Dict[str, Any]]:
        """
        Get inventory details for a serial number (to retrieve asset_type for count decrement)
        """
        try:
            query = """
                SELECT 
                    id, asset_type, make_model, configuration, serial_number,
                    location, purchase_date, warranty_start, warranty_end, is_commissioned
                FROM asset_register.inventory_table_dev
                WHERE serial_number = %(serial_number)s
                LIMIT 1
            """
            
            params = {'serial_number': serial_number}
            
            async with self.db.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(query, params)
                result = await cursor.fetchone()
                
            return result
            
        except Exception as e:
            logger.error(f"Error fetching inventory details: {str(e)}")
            raise
    
    async def delete_from_inventory(self, serial_number: str) -> Dict[str, Any]:
        """
        Delete asset from inventory by serial number
        """
        try:
            query = """
                DELETE FROM asset_register.inventory_table_dev
                WHERE serial_number = %(serial_number)s
                LIMIT 1
            """
            
            params = {'serial_number': serial_number}
            
            async with self.db.cursor() as cursor:
                await cursor.execute(query, params)
                rows_affected = cursor.rowcount
                await self.db.commit()
                
            logger.info(f"Deleted {rows_affected} row(s) from inventory for serial: {serial_number}")
            return {'success': True, 'rows_affected': rows_affected}
            
        except Exception as e:
            logger.error(f"Error deleting from inventory: {str(e)}")
            raise
    
    async def decrement_asset_count(self, asset_type: str) -> Dict[str, Any]:
        """
        Decrement asset count for the given asset type
        """
        try:
            query = """
                UPDATE asset_register.asset_type_count
                SET asset_count = GREATEST(asset_count - 1, 0)
                WHERE asset_type = %(asset_type)s
            """
            
            params = {'asset_type': asset_type}
            
            async with self.db.cursor() as cursor:
                await cursor.execute(query, params)
                rows_affected = cursor.rowcount
                await self.db.commit()
                
            logger.info(f"Decremented count for asset_type: {asset_type}, rows_affected: {rows_affected}")
            return {'success': True, 'rows_affected': rows_affected}
            
        except Exception as e:
            logger.error(f"Error decrementing asset count: {str(e)}")
            raise
