#!/bin/bash

# Inventory Management System - Quick Launcher
# This script makes it easy to start the system

echo "=================================================="
echo "  Faculty Inventory Management System"
echo "=================================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source "$SCRIPT_DIR/venv/bin/activate"

# Check if database exists
if [ ! -f "$SCRIPT_DIR/db.sqlite3" ]; then
    echo -e "${YELLOW}Database not found. Creating...${NC}"
    python "$SCRIPT_DIR/manage.py" migrate
    python "$SCRIPT_DIR/manage.py" populate_sample_data
fi

echo ""
echo -e "${GREEN}✓ System ready!${NC}"
echo ""
echo "Access points:"
echo "  → Admin Panel: http://127.0.0.1:8000/admin/"
echo "  → Dashboard:   http://127.0.0.1:8000/"
echo "  → API Root:    http://127.0.0.1:8000/api/"
echo ""
echo "Default credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "=================================================="
echo ""

# Start the server
echo -e "${BLUE}Starting Django development server...${NC}"
python "$SCRIPT_DIR/manage.py" runserver
