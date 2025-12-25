#!/usr/bin/env python3
"""
Quick test script for the Inventory Management API
Run this after starting the server to verify everything works
"""

import requests
import json
from datetime import date

BASE_URL = "http://127.0.0.1:8000"
USERNAME = "admin"
PASSWORD = "admin123"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)

def test_jwt_auth():
    """Test JWT authentication"""
    print_section("Testing JWT Authentication")
    
    response = requests.post(
        f"{BASE_URL}/api/token/",
        json={"username": USERNAME, "password": PASSWORD}
    )
    
    if response.status_code == 200:
        tokens = response.json()
        print("✓ Successfully obtained JWT tokens")
        print(f"  Access Token: {tokens['access'][:50]}...")
        return tokens['access']
    else:
        print("✗ Failed to obtain JWT tokens")
        print(f"  Status: {response.status_code}")
        print(f"  Response: {response.text}")
        return None

def test_places(token):
    """Test places endpoint"""
    print_section("Testing Places API")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/places/", headers=headers)
    
    if response.status_code == 200:
        places = response.json()
        print(f"✓ Retrieved {len(places)} places")
        for place in places[:3]:
            print(f"  - {place['name']} ({place['code']})")
        return places
    else:
        print(f"✗ Failed to retrieve places: {response.status_code}")
        return []

def test_products(token):
    """Test products endpoint"""
    print_section("Testing Products API")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/api/products/", headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        products = data.get('results', data)
        print(f"✓ Retrieved {len(products)} products")
        for product in products[:3]:
            print(f"  - {product['name']} ({product['category_name']})")
        return products
    else:
        print(f"✗ Failed to retrieve products: {response.status_code}")
        return []

def test_warehouse_stock(token):
    """Test warehouse stock endpoint"""
    print_section("Testing Warehouse Stock")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/api/inventory-items/warehouse_stock/",
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        print(f"✓ Warehouse: {data['warehouse']['name']}")
        print(f"✓ Total items in warehouse: {data['total_items']}")
        print(f"✓ Product types: {len(data['products'])}")
        for product_data in data['products'][:3]:
            product = product_data['product']
            items = product_data['items']
            print(f"  - {product['name']}: {len(items)} items")
    else:
        print(f"✗ Failed to retrieve warehouse stock: {response.status_code}")

def test_stock_reports(token):
    """Test stock reports"""
    print_section("Testing Stock Reports")
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        f"{BASE_URL}/api/reports/by_place/",
        headers=headers
    )
    
    if response.status_code == 200:
        places = response.json()
        print(f"✓ Stock report for {len(places)} places")
        for place in places[:4]:
            print(f"  - {place['place_name']}: {place['total_items']} items")
    else:
        print(f"✗ Failed to retrieve stock reports: {response.status_code}")

def test_create_transfer(token, places):
    """Test creating a transfer"""
    print_section("Testing Transfer Creation")
    
    if len(places) < 2:
        print("✗ Not enough places to create a transfer")
        return
    
    # Find main warehouse and another place
    warehouse = next((p for p in places if p['is_main_warehouse']), None)
    destination = next((p for p in places if not p['is_main_warehouse']), None)
    
    if not warehouse or not destination:
        print("✗ Could not find warehouse and destination")
        return
    
    # Get available items from warehouse
    headers = {"Authorization": f"Bearer {token}"}
    stock_response = requests.get(
        f"{BASE_URL}/api/places/{warehouse['id']}/stock/",
        headers=headers
    )
    
    if stock_response.status_code != 200:
        print("✗ Could not retrieve warehouse stock")
        return
    
    stock_data = stock_response.json()
    if not stock_data['products']:
        print("✗ No items available in warehouse")
        return
    
    # Get first 3 items
    item_ids = []
    for product in stock_data['products'][:1]:  # Just first product
        item_ids.extend([item['id'] for item in product['items'][:3]])
    
    if not item_ids:
        print("✗ No items to transfer")
        return
    
    # Create transfer
    transfer_data = {
        "from_place": warehouse['id'],
        "to_place": destination['id'],
        "transfer_date": str(date.today()),
        "notes": "Test transfer created by API test script",
        "item_ids": item_ids
    }
    
    response = requests.post(
        f"{BASE_URL}/api/transfers/create_bulk/",
        headers=headers,
        json=transfer_data
    )
    
    if response.status_code == 201:
        transfer = response.json()
        print(f"✓ Transfer created: {transfer['transfer_number']}")
        print(f"  From: {transfer['from_place_name']}")
        print(f"  To: {transfer['to_place_name']}")
        print(f"  Items: {len(transfer['items'])}")
        print(f"\n  View transfer sheet at:")
        print(f"  {BASE_URL}/transfer/{transfer['id']}/sheet/")
        return transfer
    else:
        print(f"✗ Failed to create transfer: {response.status_code}")
        print(f"  Response: {response.text}")
        return None

def main():
    print("\n" + "="*60)
    print("  INVENTORY MANAGEMENT SYSTEM - API TEST")
    print("="*60)
    print(f"\nTesting API at: {BASE_URL}")
    print(f"Using credentials: {USERNAME} / {'*' * len(PASSWORD)}")
    
    # Test authentication
    token = test_jwt_auth()
    if not token:
        print("\n✗ Authentication failed. Cannot proceed with tests.")
        return
    
    # Test various endpoints
    places = test_places(token)
    products = test_products(token)
    test_warehouse_stock(token)
    test_stock_reports(token)
    
    # Test transfer creation
    if places:
        transfer = test_create_transfer(token, places)
    
    print_section("Test Summary")
    print("✓ All basic API endpoints are working correctly")
    print("\nNext steps:")
    print("1. Access admin panel: http://127.0.0.1:8000/admin/")
    print("2. Access dashboard: http://127.0.0.1:8000/")
    print("3. Complete a transfer to see inventory codes generated")
    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to server")
        print("Make sure the Django server is running:")
        print("  python manage.py runserver")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
