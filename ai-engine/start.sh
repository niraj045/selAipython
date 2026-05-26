#!/bin/bash

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║       Python AI Engine - Launch Script           ║"
echo "║       Selenium Test Generation Service           ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${RED}❌ Error: .env file not found!${NC}"
    echo -e "${YELLOW}Please create .env file from .env.example and add your OpenAI API key${NC}"
    echo ""
    echo "Quick fix:"
    echo "  1. cp .env.example .env"
    echo "  2. nano .env"
    echo "  3. Add: OPENAI_API_KEY=sk-your-key-here"
    exit 1
fi

# Check if OpenAI API key is configured
if grep -q "sk-your-actual-api-key-here" .env; then
    echo -e "${RED}❌ Error: OpenAI API key not configured!${NC}"
    echo -e "${YELLOW}Please edit .env and replace the placeholder with your actual API key${NC}"
    echo ""
    echo "Get your API key: https://platform.openai.com/api-keys"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment not found. Running setup...${NC}"
    ./setup.sh
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Setup failed!${NC}"
        exit 1
    fi
fi

# Activate virtual environment
echo -e "${GREEN}🔌 Activating virtual environment...${NC}"
source venv/bin/activate

# Check if dependencies are installed
echo -e "${GREEN}📦 Checking dependencies...${NC}"
if ! python -c "import fastapi" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  Dependencies not installed. Installing...${NC}"
    pip install -r requirements.txt
    playwright install chromium
fi

# Check if Playwright browsers are installed
if ! python -c "from playwright.sync_api import sync_playwright; sync_playwright().start().chromium.launch().close()" 2>/dev/null; then
    echo -e "${YELLOW}🌐 Installing Playwright browsers...${NC}"
    playwright install chromium
fi

echo ""
echo -e "${GREEN}✅ All checks passed!${NC}"
echo ""
echo -e "${BLUE}🚀 Starting AI Engine...${NC}"
echo ""

# Start the server
python main.py
