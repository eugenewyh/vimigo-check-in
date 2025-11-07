#!/bin/bash

# Start Backend Server for Vimigo Check-in Tool

echo "🚀 Starting Vimigo Check-in Backend Server..."

cd backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies if needed
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Install Playwright browsers if not already installed
if ! playwright show-browsers | grep -q "chromium"; then
    echo "🎭 Installing Playwright browsers (first time only)..."
    playwright install chromium
fi

# Start the server
echo "✅ Starting FastAPI server on http://localhost:8000"
echo "📚 API documentation available at http://localhost:8000/docs"
echo ""
python main.py
