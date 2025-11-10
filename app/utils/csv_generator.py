import csv
import io
import base64
from typing import List, Dict

def generate_csv_from_assets(assets: List[Dict]) -> str:
    if not assets:
        return ""
    
    output = io.StringIO()
    
    fieldnames = assets[0].keys()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    
    writer.writeheader()
    writer.writerows(assets)
    
    csv_content = output.getvalue()
    output.close()
    
    return csv_content

def generate_csv_from_inventory(inventory: List[Dict]) -> str:
    if not inventory:
        return ""
    
    output = io.StringIO()
    
    fieldnames = inventory[0].keys()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    
    writer.writeheader()
    writer.writerows(inventory)
    
    csv_content = output.getvalue()
    output.close()
    
    return csv_content

def csv_to_base64(csv_content: str) -> str:
    return base64.b64encode(csv_content.encode('utf-8')).decode('utf-8')