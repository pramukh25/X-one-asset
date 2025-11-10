# Inventory Create API - Test Commands

## 1. Create Single Inventory Item
```bash
curl -X POST "http://localhost:8000/api/v1/itsm/inventory/create" \
  -H "Content-Type: application/json" \
  -d '{
    "assetType": "Laptop",
    "makeModel": "Dell Latitude 5420",
    "configuration": "i5, 16GB RAM, 512GB SSD",
    "serialNumber": "DL123456789",
    "location": "Bangalore",
    "purchaseDate": "2024-01-15",
    "warrantyStart": "2024-01-15",
    "warrantyEnd": "2027-01-15",
    "isCommissioned": false
  }'
```

## 2. Create Multiple Inventory Items
```bash
curl -X POST "http://localhost:8000/api/v1/itsm/inventory/create" \
  -H "Content-Type: application/json" \
  -d '[
    {
      "assetType": "Laptop",
      "makeModel": "HP EliteBook 840",
      "configuration": "i7, 32GB RAM, 1TB SSD",
      "serialNumber": "HP987654321",
      "location": "Mumbai",
      "purchaseDate": "2024-02-20",
      "warrantyStart": "2024-02-20",
      "warrantyEnd": "2027-02-20",
      "isCommissioned": false
    },
    {
      "assetType": "Monitor",
      "makeModel": "Dell UltraSharp 27",
      "configuration": "27 inch, 4K",
      "serialNumber": "MON123456",
      "location": "Bangalore",
      "purchaseDate": "2024-03-10",
      "warrantyStart": "2024-03-10",
      "warrantyEnd": "2027-03-10",
      "isCommissioned": false
    }
  ]'
```

## 3. Create Item with Minimal Fields
```bash
curl -X POST "http://localhost:8000/api/v1/itsm/inventory/create" \
  -H "Content-Type: application/json" \
  -d '{
    "assetType": "Mouse",
    "makeModel": "Logitech MX Master 3",
    "serialNumber": "MX123456",
    "location": "Delhi"
  }'
```

## Expected Response (Single Item Success)
```json
{
  "success": true,
  "message": "Inventory items created successfully",
  "data": [
    {
      "success": true,
      "serialNumber": "DL123456789",
      "assetType": "Laptop",
      "message": "Inventory item created successfully",
      "id": 123
    }
  ]
}
```

## Expected Response (Multiple Items)
```json
{
  "success": true,
  "message": "Inventory items created successfully",
  "data": [
    {
      "success": true,
      "serialNumber": "HP987654321",
      "assetType": "Laptop",
      "message": "Inventory item created successfully",
      "id": 124
    },
    {
      "success": true,
      "serialNumber": "MON123456",
      "assetType": "Monitor",
      "message": "Inventory item created successfully",
      "id": 125
    }
  ]
}
```

## Expected Response (Duplicate Serial Number Error)
```json
{
  "success": true,
  "message": "Inventory items created successfully",
  "data": [
    {
      "success": false,
      "serialNumber": "DL123456789",
      "assetType": "Laptop",
      "message": "Serial number already exists in inventory",
      "errorCode": "CREATION_ERROR"
    }
  ]
}
```

## Request Body Fields

### Required Fields:
- `assetType` - Type of asset (e.g., Laptop, Monitor, Mouse)
- `makeModel` - Make and model of the asset
- `serialNumber` - Unique serial number
- `location` - Physical location of the asset

### Optional Fields:
- `configuration` - Technical specifications (default: null)
- `purchaseDate` - Date of purchase in YYYY-MM-DD format (default: null)
- `warrantyStart` - Warranty start date in YYYY-MM-DD format (default: null)
- `warrantyEnd` - Warranty end date in YYYY-MM-DD format (default: null)
- `isCommissioned` - Commission status, true/false (default: false)

## Notes
- Serial numbers must be unique across the inventory
- Supports both single item and bulk creation
- Date format: YYYY-MM-DD
- isCommissioned defaults to false if not provided
- Returns individual success/failure status for each item in bulk operations
