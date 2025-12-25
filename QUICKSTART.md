# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Setup Environment
```bash
# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Database Setup
```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Optional: Load sample data
python manage.py populate_sample_data
```

### Step 3: Start the Server
```bash
python manage.py runserver
```

### Step 4: Access the System

**Admin Panel**: http://127.0.0.1:8000/admin/
- Use your superuser credentials

**API Root**: http://127.0.0.1:8000/api/
- Browse available endpoints

### Step 5: Test the API

Run the test script:
```bash
python test_api.py
```

## 📋 Common Tasks

### Create a Stock Entry (API)

```bash
curl -X POST http://127.0.0.1:8000/api/stock-entries/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product": 1,
    "quantity": 10,
    "entry_date": "2025-12-25",
    "source": "Tech Suppliers Inc",
    "reference_number": "PO-2025-001"
  }'
```

Items are automatically created in the main warehouse **without inventory codes**.

### Create a Transfer (API)

```bash
curl -X POST http://127.0.0.1:8000/api/transfers/create_bulk/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from_place": 1,
    "to_place": 2,
    "transfer_date": "2025-12-25",
    "item_ids": [1, 2, 3],
    "notes": "Transfer for new lab setup"
  }'
```

**Important**: Inventory codes are **automatically generated** when items leave the main warehouse for the first time!

### Complete a Transfer

```bash
curl -X POST http://127.0.0.1:8000/api/transfers/{id}/complete/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from_signature": "Ahmed Ben Ali",
    "to_signature": "Dr. Mohamed Trabelsi"
  }'
```

Or via admin panel: Go to Transfers → Select transfer → Change status to "completed"

## 🔑 API Quick Reference

### Get JWT Token
```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### List All Places
```bash
curl http://127.0.0.1:8000/api/places/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Get Warehouse Stock
```bash
curl http://127.0.0.1:8000/api/inventory-items/warehouse_stock/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Create Stock Entry
```bash
curl -X POST http://127.0.0.1:8000/api/stock-entries/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product": 1,
    "quantity": 10,
    "entry_date": "2025-12-24",
    "source": "Supplier Name"
  }'
```

### Create Transfer
```bash
curl -X POST http://127.0.0.1:8000/api/transfers/create_bulk/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from_place": 1,
    "to_place": 2,
    "transfer_date": "2025-12-24",
    "item_ids": [1, 2, 3],
    "notes": "Transfer notes"
  }'
```

## 💡 Key Concepts

### Inventory Code Generation

- Codes are **NOT** generated when items arrive
- Codes are **automatically generated** when items are transferred OUT of the main warehouse for the first time
- Format: `YY-CATEGORY-NNN` (e.g., `25-IT-001`)
- Sequential per category per year
- Thread-safe and unique

### Transfer Workflow

1. **Create Transfer**: Select items from source place
2. **Pending Status**: Transfer is created but not completed
3. **Complete Transfer**: 
   - Items move to destination
   - If source is main warehouse, inventory codes are assigned
   - Signatures are recorded

### Places

- **Main Warehouse (Magasin)**: Default location for all incoming stock
- **Other Places**: Offices, labs, etc. - items are transferred here from warehouse

## 🎯 Example Workflow

1. **Receive new computers**:
   - Create Stock Entry: 10 x Dell Desktop Computer
   - Items automatically created in Main Warehouse (no codes yet)

2. **Transfer to Computer Lab 1**:
   - Create Transfer from Main Warehouse to Lab 1
   - Select 5 computers
   - Complete the transfer
   - **Codes automatically generated**: `25-IT-001` through `25-IT-005`

3. **Check Lab Stock**:
   - Query stock by place API endpoint
   - See all items in Lab 1 with their inventory codes

## 🔧 Troubleshooting

### Server won't start
```bash
# Check if port is in use
lsof -i :8000

# Kill existing process if needed
kill -9 <PID>

# Restart server
python manage.py runserver
```

### Can't login
- Default credentials: `admin` / `admin123`
- Reset password:
  ```bash
  python manage.py changepassword admin
  ```

### No items in warehouse
- Run sample data population:
  ```bash
  python manage.py populate_sample_data
  ```

### API returns 401 Unauthorized
- Get a new JWT token (they expire after 8 hours)
- Make sure to include `Authorization: Bearer TOKEN` header

## 📞 Support

Check the full README.md for detailed documentation.

---
**System Status**: ✅ Running and ready to use!
