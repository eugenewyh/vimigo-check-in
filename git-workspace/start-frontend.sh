#!/bin/bash

# Start Frontend for Vimigo Check-in Tool

echo "🚀 Starting Vimigo Check-in Frontend..."

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

# Start the development server
echo "✅ Starting Next.js development server on http://localhost:3000"
echo ""
npm run dev
