#!/bin/bash

# Resume Improver - Quick Start & Test Script

echo "========================================="
echo "Resume Improver - Setup & Test"
echo "========================================="
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Creating..."
    python3 -m venv venv
fi

# Activate venv
echo "✓ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "✓ Installing dependencies..."
venv/bin/pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "✓ Creating .env file..."
    cp .env.example .env
fi

# Test imports
echo "✓ Testing imports..."
venv/bin/python3 << EOF
try:
    from main import app
    from parser import parse_resume
    from ai_helper import generate_suggestions
    from database import save_job
    print("✓ All modules imported successfully")
except Exception as e:
    print(f"❌ Import error: {e}")
    exit(1)
EOF

if [ $? -ne 0 ]; then
    echo "❌ Setup failed"
    exit 1
fi

echo ""
echo "========================================="
echo "✓ Setup Complete!"
echo "========================================="
echo ""
echo "To start the application:"
echo "  ./start_all.sh"
echo ""
echo "Or manually:"
echo "  Backend:  uvicorn main:app --reload"
echo "  Frontend: cd frontend && python3 -m http.server 8001"
echo ""
echo "Then visit:"
echo "  Frontend: http://localhost:8001"
echo "  API Docs: http://localhost:8000/docs"
echo ""
