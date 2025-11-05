import logging
from typing import List
from app.utils.azure_ad import search_azure_ad_users
from app.models.azure_user import AzureUserResponse
from app.utils.helpers import api_response

logger = logging.getLogger(__name__)


class AzureUserController:
    def __init__(self, db=None):
        pass

    async def suggest_users(self, name: str):
        """
        Search Azure AD users by name substring
        """
        try:
            if not name or not name.strip():
                return api_response(
                    success=True,
                    message="No search query provided",
                    data=[],
                    status_code=200
                )

            users = await search_azure_ad_users(name.strip())

            user_responses = [AzureUserResponse(**user) for user in users]

            return api_response(
                success=True,
                message="Users found successfully",
                data=[user.dict() for user in user_responses],
                status_code=200
            )

        except Exception as e:
            logger.error(f"Error searching users: {str(e)}", exc_info=True)
            return api_response(
                success=False,
                message=f"Error searching users: {str(e)}",
                data=None,
                status_code=500
            )