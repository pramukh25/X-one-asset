from pydantic_settings import BaseSettings
from typing import Optional, Dict


class Settings(BaseSettings):
    app_name: str
    debug: bool
    host: str
    port: int
    base_url: str  

    it_email: str
    it_email_bangalore: str
    it_email_other: str

    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str

    pool_size: int
    max_overflow: int
    pool_timeout: int
    pool_recycle: int
    
    tenant_id: str
    client_id: str
    client_secret: str
    
    email_user: str
    
    stored_procedures: Dict[str, str] = {
        "get_assets": "sp_get_assets",
        "create_asset": "sp_create_asset",
        "update_asset": "sp_update_asset",
        "delete_asset": "sp_delete_asset",
        "delete_asset_by_serial": "sp_delete_asset_by_serial",
        "bulk_create_assets": "sp_bulk_create_assets",
        "get_inventory": "sp_get_inventory",
        "create_inventory": "sp_create_inventory",
        "get_inventory_for_export": "sp_get_inventory_for_export",
        "get_assets_by_employee": "sp_get_assets_by_employee",
        "get_location_asset_count": "sp_get_location_asset_count",
        "get_asset_type_count": "sp_get_asset_type_count",
        "create_asset_type_category": "sp_create_asset_type_category",
        "suggest_assets": "sp_suggest_assets",
        "update_inventory_commission_status": "sp_update_inventory_commission_status",
        "delete_inventory_asset": "sp_delete_inventory_asset"
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()