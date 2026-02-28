#!/bin/bash
# XHS Tools - Complete Setup Script
# Run this after cloning the repository

set -e

echo "=========================================="
echo "  XHS Tools - Installation Script"
echo "=========================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Check Python version
echo -e "\n${YELLOW}[1/6] Checking Python version...${NC}"
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"

# Create backend virtual environment
echo -e "\n${YELLOW}[2/6] Setting up backend virtual environment...${NC}"
cd "$PROJECT_ROOT/backend"
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo "Created .venv directory"
fi

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
echo -e "\n${YELLOW}[3/6] Upgrading pip...${NC}"
pip install --upgrade pip

# Install backend dependencies
echo -e "\n${YELLOW}[4/6] Installing backend dependencies...${NC}"
pip install -r requirements.txt

# Install Playwright browsers
echo -e "\n${YELLOW}[5/6] Installing Playwright browsers...${NC}"
playwright install chromium

# Create .env file if not exists
if [ ! -f ".env" ]; then
    echo -e "\n${YELLOW}Creating .env file from .env.example...${NC}"
    cp .env.example .env
    echo "Please edit backend/.env to configure your settings"
fi

# Create data directories
mkdir -p data/notes data/exports data/downloads

# Deactivate virtual environment
deactivate

cd "$PROJECT_ROOT"

# Setup frontend (if node exists)
echo -e "\n${YELLOW}[6/6] Setting up frontend...${NC}"
if command -v npm &> /dev/null; then
    cd "$PROJECT_ROOT/frontend"
    if [ -f "package.json" ]; then
        npm install
        echo "Frontend dependencies installed"
    fi
    cd "$PROJECT_ROOT"
else
    echo -e "${RED}npm not found, skipping frontend setup${NC}"
fi

echo -e "\n${GREEN}=========================================="
echo "  Installation Complete!"
echo "==========================================${NC}"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env to configure your settings"
echo "2. Start backend:  cd backend && source .venv/bin/activate && uvicorn app.main:app --reload"
echo "3. Start frontend: cd frontend && npm run dev"
echo "4. Load extension: Open Chrome -> chrome://extensions -> Load unpacked -> browser-extension"
echo ""
