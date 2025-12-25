# 📦 Faculty Inventory Management System

<div align="center">

![Django](https://img.shields.io/badge/Django-5.0+-092E20?style=for-the-badge&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.14+-red?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

A professional REST API for inventory management built with Django REST Framework, featuring JWT authentication and complete inventory tracking across multiple locations.

[Features](#-features) • [Quick Start](#-quick-start) • [API Endpoints](#-api-endpoints)

</div>

---

## ✨ Features

### 🔐 Security & Authentication
- **JWT Authentication** - Secure token-based authentication with refresh tokens
- **Permission-based Access** - Role-based access control
- **CSRF Protection** - Built-in Django security

### 📦 Inventory Management
- **Stock Management** - Track incoming products and inventory items
- **Multi-Place Tracking** - Manage inventory across multiple locations
- **Smart Transfers** - Transfer items between places with automatic inventory code generation
- **Inventory Code System** - Auto-generated codes (format: `YY-CAT-NNN`)

### � API Features
- **RESTful API** - Complete CRUD operations for all resources
- **Browsable API** - Django REST Framework browsable interface
- **Filtering & Search** - Advanced querying capabilities
- **Pagination** - Efficient data handling for large datasets

## 🏗️ Architecture

### Key Design Decisions

1. **Inventory Code Generation**: Codes are generated ONLY when items leave the main warehouse for the first time
   - Format: `YY-CAT-NNN` (e.g., `25-IT-001`)
   - Thread-safe sequence generation using database locks
   
2. **No Pricing**: System tracks only quantities and locations, not monetary values

3. **Main Warehouse (Magasin)**: All incoming stock enters the main warehouse first, then transfers to other places

4. **Transfer Tracking**: Complete transfer history with item tracking and status management

## 📋 Requirements

- Python 3.11+
- Django 5.0+
- PostgreSQL (recommended) or SQLite (development)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/inventory-management-api.git
cd inventory-management-api
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Copy `.env.example` to `.env` and configure:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Edit `.env` with your settings:

```env
SECRET_KEY=your-secret-key-here-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Database Migration

```bash
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
```

### 5. Create Initial Data

```bash
python manage.py shell
```

Then run:

```python
from inventory.models import Place, Category

# Create main warehouse
magasin = Place.objects.create(
    name="Main Warehouse",
    name_ar="المخزن الرئيسي",
    code="MAG",
    is_main_warehouse=True,
    responsible_name="Ahmed Ben Ali",
    responsible_title="Warehouse Manager"
)

# Create other places
dean_office = Place.objects.create(
    name="Dean's Office",
    name_ar="مكتب العميد",
    code="DEAN",
    responsible_name="Dr. Fatima Mansouri",
    responsible_title="Dean"
)

cs_office = Place.objects.create(
    name="Computer Science HOD Office",
    name_ar="مكتب رئيس قسم الإعلامية",
    code="CS-HOD",
    responsible_name="Dr. Mohamed Trabelsi",
    responsible_title="Head of Department"
)

lab1 = Place.objects.create(
    name="Computer Lab 1",
    name_ar="مخبر الإعلامية 1",
    code="LAB1",
    responsible_name="Eng. Salma Karray",
    responsible_title="Lab Technician"
)

# Create categories
it_cat = Category.objects.create(
    name="Information Technology",
    name_ar="تكنولوجيا المعلومات",
    code="IT",
    description="Computer hardware, peripherals, and IT equipment"
)

lab_cat = Category.objects.create(
    name="Laboratory Equipment",
    name_ar="معدات المختبر",
    code="LAB",
    description="Scientific and laboratory equipment"
)

furniture_cat = Category.objects.create(
    name="Furniture",
    name_ar="الأثاث",
    code="FUR",
    description="Office furniture and fixtures"
)

print("✅ Initial data created successfully!")
```

### 6. Run Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/admin/` to access the admin panel.

## � Usage

### Admin Panel

1. Go to `http://127.0.0.1:8000/admin/`
2. Login with superuser credentials
3. Manage places, categories, products, and inventory

### API Endpoints

#### Authentication

```bash
# Get JWT token
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password"}'

# Response
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}

# Use token in subsequent requests
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://127.0.0.1:8000/api/places/
```

#### Core Endpoints

- **Places**: `/api/places/`
- **Categories**: `/api/categories/`
- **Products**: `/api/products/`
- **Stock Entries**: `/api/stock-entries/`
- **Inventory Items**: `/api/inventory-items/`
- **Transfers**: `/api/transfers/`
- **Reports**: `/api/reports/by_place/`, `/api/reports/by_category/`

### Create Stock Entry (API)

```bash
curl -X POST http://127.0.0.1:8000/api/stock-entries/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product": 1,
    "quantity": 10,
    "entry_date": "2025-12-24",
    "source": "Tech Suppliers Inc",
    "reference_number": "PO-2025-001"
  }'
```

### Create Transfer (API)

```bash
curl -X POST http://127.0.0.1:8000/api/transfers/create_bulk/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from_place": 1,
    "to_place": 2,
    "transfer_date": "2025-12-24",
    "item_ids": [1, 2, 3],
    "notes": "Transfer for new lab setup"
  }'
```

### Complete Transfer

```bash
curl -X POST http://127.0.0.1:8000/api/transfers/{id}/complete/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "from_signature": "Ahmed Ben Ali",
    "to_signature": "Dr. Mohamed Trabelsi"
  }'
```

## 📁 API Response Examples

### List Places

```json
[
  {
    "id": 1,
    "name": "Main Warehouse",
    "code": "MAG",
    "is_main_warehouse": true,
    "responsible_name": "Ahmed Ben Ali",
    "responsible_title": "Warehouse Manager"
  }
]
```

### Stock Entry Response

```json
{
  "id": 1,
  "product": 1,
  "quantity": 10,
  "entry_date": "2025-12-24",
  "source": "Tech Suppliers Inc",
  "reference_number": "PO-2025-001",
  "created_at": "2025-12-24T10:30:00Z"
}

## 🗂️ Project Structure

```
inventory_project/
├── inventory/              # Main Django app
│   ├── models.py          # 8 models (Place, Category, Product, etc.)
│   ├── serializers.py     # DRF serializers
│   ├── views.py           # API viewsets
│   ├── urls.py            # URL routing
│   ├── admin.py           # Admin panel configuration
│   ├── tests.py           # Unit tests
│   └── management/        # Management commands
│       └── commands/
│           └── populate_sample_data.py
├── inventory_project/   # Project settings
│   ├── settings.py      # Django configuration
│   ├── urls.py          # Main URL routing
│   └── wsgi.py          # WSGI config
├── manage.py            # Django CLI
├── requirements.txt     # Dependencies
├── test_api.py          # API test script
├── db.sqlite3           # SQLite database
├── README.md
└── QUICKSTART.md
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### JWT Settings

Token lifetimes (configured in `settings.py`):
- **Access Token**: 8 hours
- **Refresh Token**: 1 day

### Pagination

Default page size: 50 items per page

## 📦 Models

### Core Models

1. **Place** - Storage locations (warehouses, offices, labs)
2. **Category** - Product categories with code prefixes
3. **Product** - Product definitions with specifications
4. **StockEntry** - Incoming stock records
5. **InventoryItem** - Individual tracked items
6. **Transfer** - Transfer records between places
7. **TransferItem** - Items included in transfers
## 🧪 Testing

Run tests:

```bash
python manage.py test inventory
```

Test the API:

```bash
python test_api.py
```

## 📦 API Documentation

Browsable API available at:
- `http://127.0.0.1:8000/api/` (requires authentication)

Use Django REST Framework's browsable API to explore endpoints interactively.

## 🔒 Security

- JWT tokens for API authentication
- CSRF protection for forms
- Password validation
- HTTPS recommended for production

## 🚀 Production Deployment

### Prepare for Production

1. Set `DEBUG=False` in `.env`
2. Update `ALLOWED_HOSTS`
3. Use PostgreSQL database
4. Configure static files serving
5. Use gunicorn/uwsgi
6. Set up nginx reverse proxy
7. Enable HTTPS

### Collect Static Files

```bash
python manage.py collectstatic
```

### Example Gunicorn Command

```bash
gunicorn inventory_project.wsgi:application --bind 0.0.0.0:8000
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Test thoroughly
4. Submit a pull request

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details

## 🎯 Roadmap

Potential enhancements:
- [ ] Email notifications for transfer approvals
- [ ] Barcode/QR code generation for items
- [ ] Mobile app for scanning and transfers
- [ ] Advanced reporting and analytics
- [ ] Item maintenance and repair tracking
- [ ] Multi-language support expansion
- [ ] Export to Excel/PDF reports
- [ ] Item depreciation tracking (without prices)

---

**Status**: Production Ready ✅

**Last Updated**: December 24, 2025
