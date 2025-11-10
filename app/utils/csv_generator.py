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
    """Generate CSV from inventory data - matches asset download pattern"""
    if not inventory:
        return ""
    
    output = io.StringIO()
    
    fieldnames = [
        'id',
        'asset_type',
        'make_model',
        'configuration',
        'serial_number',
        'location',
        'purchase_date',
        'warranty_start',
        'warranty_end',
        'is_commissioned'
    ]
    
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore', quoting=csv.QUOTE_ALL)
    
    writer.writeheader()
    
    for row in inventory:
        formatted_row = row.copy()
        
        for date_field in ['purchase_date', 'warranty_start', 'warranty_end']:
            if date_field in formatted_row and formatted_row[date_field]:
                date_value = formatted_row[date_field]
                if hasattr(date_value, 'strftime'):
                    formatted_row[date_field] = date_value.strftime('%Y-%m-%d')
                elif isinstance(date_value, str):
                    formatted_row[date_field] = date_value
                else:
                    formatted_row[date_field] = ''
            else:
                formatted_row[date_field] = ''
        
        if 'is_commissioned' in formatted_row:
            formatted_row['is_commissioned'] = 'Yes' if formatted_row['is_commissioned'] == 1 else 'No'
        
        writer.writerow(formatted_row)
    
    csv_content = output.getvalue()
    output.close()
    
    return csv_content

def csv_to_base64(csv_content: str) -> str:
    return base64.b64encode(csv_content.encode('utf-8')).decode('utf-8')