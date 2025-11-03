from msal import ConfidentialClientApplication
from app.config import settings
import logging
import requests

logger = logging.getLogger(__name__)

class MicrosoftGraphClient:
    def __init__(self):
        self.msal_config = {
            "authority": f"https://login.microsoftonline.com/{settings.tenant_id}",
            "client_id": settings.client_id,
            "client_secret": settings.client_secret,
            "scope": ["https://graph.microsoft.com/.default"]
        }
        self.cca = ConfidentialClientApplication(
            client_id=self.msal_config["client_id"],
            authority=self.msal_config["authority"],
            client_credential=self.msal_config["client_secret"]
        )
        self.access_token = None

    async def get_access_token(self):
        try:
            result = self.cca.acquire_token_for_client(scopes=self.msal_config["scope"])
            if "access_token" in result:
                self.access_token = result["access_token"]
                logger.info("Access token acquired successfully")
                return self.access_token
            else:
                logger.error(f"Failed to acquire token: {result.get('error_description')}")
                raise Exception("Failed to acquire access token")
        except Exception as e:
            logger.error(f"Error acquiring access token: {str(e)}")
            raise

    async def send_email(self, to_email: str, subject: str, body_html: str, attachments: list = None):
        try:
            await self.get_access_token()
            
            mail_object = {
                "message": {
                    "subject": subject,
                    "body": {
                        "contentType": "HTML",
                        "content": body_html
                    },
                    "toRecipients": [
                        {"emailAddress": {"address": to_email}}
                    ]
                },
                "saveToSentItems": True
            }
            
            if attachments:
                mail_object["message"]["attachments"] = attachments
            
            response = requests.post(
                f"https://graph.microsoft.com/v1.0/users/{settings.email_user}/sendMail",
                headers={
                    "Authorization": f"Bearer {self.access_token}",
                    "Content-Type": "application/json"
                },
                json=mail_object
            )
            
            if response.status_code == 202:
                logger.info(f"Email sent successfully to {to_email}")
                return {"success": True, "message": "Email sent successfully"}
            else:
                logger.error(f"Failed to send email: {response.text}")
                return {"success": False, "error": response.text}
                
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return {"success": False, "error": str(e)}

graph_client = MicrosoftGraphClient()