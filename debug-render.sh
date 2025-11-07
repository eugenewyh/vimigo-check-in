#!/bin/bash

# Render CLI Debug Script
# This script helps you debug your deployed backend on Render

echo "🔍 Render Backend Debugging Tool"
echo "================================="
echo ""

# Check if authenticated
if ! render whoami &> /dev/null; then
    echo "❌ Not authenticated with Render CLI"
    echo ""
    echo "To authenticate:"
    echo "1. Go to https://dashboard.render.com"
    echo "2. Click profile icon → Account Settings → API Keys"
    echo "3. Create API Key and copy it"
    echo "4. Run: export RENDER_API_KEY='your-key-here'"
    echo ""
    echo "Then run this script again."
    exit 1
fi

echo "✅ Authenticated as: $(render whoami)"
echo ""

# List services
echo "📋 Your Render Services:"
echo "------------------------"
render services list
echo ""

# Get service name
read -p "Enter your backend service name (e.g., vimigo-backend): " SERVICE_NAME

if [ -z "$SERVICE_NAME" ]; then
    echo "❌ Service name cannot be empty"
    exit 1
fi

echo ""
echo "🔍 Fetching logs for: $SERVICE_NAME"
echo "===================================="
echo ""

# Show recent logs
render logs $SERVICE_NAME --tail 100

echo ""
echo "📊 Service Status:"
echo "------------------"
render services show $SERVICE_NAME

echo ""
echo "🎯 Quick Actions:"
echo "-----------------"
echo "1. View live logs: render logs $SERVICE_NAME --follow"
echo "2. Restart service: render services restart $SERVICE_NAME"
echo "3. Check env vars: render env-vars list $SERVICE_NAME"
echo ""
