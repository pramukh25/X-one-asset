import aiohttp
from typing import List, Dict, Any
import logging
from app.config import settings

logger = logging.getLogger(__name__)


async def search_azure_ad_users(query: str) -> List[Dict[str, Any]]:
    """Search Azure AD users by display name substring"""
    
    token_url = f"https://login.microsoftonline.com/{settings.tenant_id}/oauth2/v2.0/token"
    token_data = {
        'client_id': settings.client_id,
        'client_secret': settings.client_secret,
        'scope': 'https://graph.microsoft.com/.default',
        'grant_type': 'client_credentials'
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(token_url, data=token_data) as token_response:
                token_result = await token_response.json()
                access_token = token_result.get('access_token')
            
            search_url = (
                f"https://graph.microsoft.com/v1.0/users"
                f"?$filter=startswith(displayName,'{query}')"
                f"&$select=id,displayName,mail,mobilePhone,jobTitle,department,officeLocation,employeeId,companyName"
            )
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'ConsistencyLevel': 'eventual'
            }
            
            async with session.get(search_url, headers=headers) as response:
                data = await response.json()
                users = data.get('value', [])
                
                transformed_users = []
                for user in users:
                    if user.get('displayName') and user.get('mail'):
                        reporting_manager = await get_user_manager(session, access_token, user.get('mail'))
                        
                        transformed_users.append({
                            'employeeCode': user.get('employeeId') or user.get('id') or '',
                            'username': user.get('displayName') or '',
                            'location': user.get('officeLocation') or '',
                            'designation': user.get('jobTitle') or '',
                            'division': user.get('companyName') or '',
                            'department': user.get('department') or '',
                            'mobileNumber': user.get('mobilePhone') or '',
                            'emailId': user.get('mail') or '',
                            'divisionalHead': '',
                            'reportingManager': reporting_manager.get('name', ''),
                            'reportingManagerEmail': reporting_manager.get('email', '')
                        })
                
                logger.info(f"Found {len(transformed_users)} users for query: {query}")
                return transformed_users
                
    except Exception as e:
        logger.error(f"Error searching Azure AD: {str(e)}")
        raise


async def get_user_manager(
    session: aiohttp.ClientSession,
    access_token: str,
    user_email: str
) -> Dict[str, str]:
    """Get user's reporting manager details from Azure AD"""
    
    try:
        user_principal = user_email.replace('@arche.global', '')

        manager_url = f"https://graph.microsoft.com/v1.0/users/{user_principal}@arche.global/manager"

        headers = {
            'Authorization': f'Bearer {access_token}',
            'ConsistencyLevel': 'eventual'
        }

        async with session.get(manager_url, headers=headers) as response:
            if response.status == 200:
                manager_data = await response.json()

                manager_name = manager_data.get('displayName', '')
                manager_email = (
                    manager_data.get('mail')
                    or manager_data.get('userPrincipalName')
                    or ''
                )

                logger.info(
                    f"Found manager '{manager_name}' ({manager_email}) for user '{user_email}'"
                )

                return {
                    'name': manager_name,
                    'email': manager_email
                }

            else:
                logger.warning(
                    f"No manager found for user '{user_email}' (status: {response.status})"
                )

                return {
                    'name': '',
                    'email': ''
                }

    except Exception as e:
        logger.error(f"Error fetching manager for {user_email}: {str(e)}")

        return {
            'name': '',
            'email': ''
        }