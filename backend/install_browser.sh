#!/bin/bash

# Install Playwright browser dependencies

echo "🎭 Installing Playwright and browser dependencies..."

# Install Python packages
pip install playwright

# Install Playwright browsers (Chromium)
echo "📦 Installing Chromium browser for Playwright..."
playwright install chromium

# Install system dependencies (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🐧 Installing system dependencies for Linux..."
    playwright install-deps chromium
fi

echo "✅ Playwright installation complete!"
echo ""
echo "You can now run the application with browser automation enabled."
