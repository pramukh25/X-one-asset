from pydantic_settings import BaseSettings
from typing import Optional, Dict


class Settings(BaseSettings):
    app_name: str
    debug: bool
    host: str
    port: int

    it_email: str

    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str

    pool_size: int
    max_overflow: int
    pool_timeout: int
    pool_recycle: int
    
    # Microsoft Graph API
    tenant_id: str
    client_id: str
    client_secret: str
    
    # Email
    email_user: str
    
    stored_procedures: Dict[str, str] = {
        "get_assets": "sp_get_assets",
        "create_asset": "sp_create_asset",
        "update_asset": "sp_update_asset",
        "delete_asset": "sp_delete_asset",
        "bulk_create_assets": "sp_bulk_create_assets"
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()