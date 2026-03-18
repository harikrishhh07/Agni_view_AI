#!/bin/bash

# 🔥 Agniview AI - One-Command Setup Script
# Run this to set up both backend and frontend

set -e  # Exit on error

echo "🔥 Agniview AI - Fire Detection System Setup"
echo "=============================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${BLUE}📋 Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}❌ Python 3 not found. Please install Python 3.9+${NC}"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo -e "${YELLOW}❌ Node.js not found. Please install Node.js 16+${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"
echo ""

# Backend Setup
echo -e "${BLUE}⚙️ Setting up Backend...${NC}"
cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt > /dev/null

echo -e "${GREEN}✅ Backend setup complete${NC}"
echo ""

# Frontend Setup
echo -e "${BLUE}⚙️ Setting up Frontend...${NC}"
cd ../frontend

echo "Installing Node dependencies..."
npm install --legacy-peer-deps > /dev/null

echo -e "${GREEN}✅ Frontend setup complete${NC}"
echo ""

# Summary
echo -e "${GREEN}=============================================="
echo "✅ Setup Complete!"
echo "==============================================\n"

echo -e "${BLUE}🚀 To start the application:${NC}\n"

echo -e "${YELLOW}Terminal 1 - Backend:${NC}"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""

echo -e "${YELLOW}Terminal 2 - Frontend:${NC}"
echo "  cd frontend"
echo "  npm run dev"
echo ""

echo -e "${BLUE}🌐 Then open:${NC}"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""

echo -e "${GREEN}Happy Fire Detecting! 🔥${NC}"
