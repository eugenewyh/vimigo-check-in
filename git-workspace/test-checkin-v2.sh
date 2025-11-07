#!/bin/bash

# Test Check-in Script v2 (with timeout handling)
# Tests the deployed backend check-in functionality

echo "🧪 Testing Vimigo Check-in API"
echo "==============================="
echo ""

# Configuration
BACKEND_URL="https://vimigo-backend.onrender.com"
API_KEY="e0b6cce7f50eb2e267f588174d02b7a49435da96d50c79b2da6c2530081ba05a"

# Allow custom backend URL
if [ ! -z "$1" ]; then
    BACKEND_URL="$1"
fi

echo "Backend URL: $BACKEND_URL"
echo ""

# Test 1: Health Check with timeout
echo "1️⃣  Testing Health Endpoint..."
echo "------------------------------"
echo "⏳ Waiting for backend to wake up (may take 30-60 seconds)..."

# Use timeout and show progress
HEALTH_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" --max-time 90 "$BACKEND_URL/" 2>&1)
EXIT_CODE=$?

if [ $EXIT_CODE -eq 28 ]; then
    echo "❌ Request timed out after 90 seconds"
    echo "   The backend might be down or very slow"
    echo ""
    echo "🔍 Try:"
    echo "   1. Wait a minute and try again"
    echo "   2. Check Render dashboard: https://dashboard.render.com"
    echo "   3. Restart the service from Render dashboard"
    exit 1
fi

if echo "$HEALTH_RESPONSE" | grep -q "HTTP_CODE:200"; then
    echo "✅ Backend is healthy!"
    echo "$HEALTH_RESPONSE" | sed '$d' | python3 -m json.tool 2>/dev/null || echo "$HEALTH_RESPONSE" | sed '$d'
else
    HTTP_CODE=$(echo "$HEALTH_RESPONSE" | grep "HTTP_CODE" | cut -d: -f2)
    echo "⚠️  Backend returned HTTP $HTTP_CODE"
    echo "$HEALTH_RESPONSE" | sed '$d'
fi
echo ""

# Test 2: Status Check
echo "2️⃣  Testing Status Endpoint..."
echo "------------------------------"
STATUS_RESPONSE=$(curl -s --max-time 30 "$BACKEND_URL/api/status" 2>&1)

if [ $? -eq 0 ]; then
    echo "$STATUS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$STATUS_RESPONSE"
else
    echo "❌ Failed to get status"
fi
echo ""

# Test 3: Quick Check-in
echo "3️⃣  Testing Quick Check-in..."
echo "------------------------------"
echo "⚠️  This will perform an actual check-in!"
echo ""
read -p "Continue? (y/N): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "⏳ Sending check-in request (may take 30-60 seconds)..."

    CHECKIN_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" --max-time 120 \
        -X POST "$BACKEND_URL/api/quick-checkin" \
        -H "x-api-key: $API_KEY" \
        -H "Content-Type: application/json" 2>&1)

    EXIT_CODE=$?

    if [ $EXIT_CODE -eq 28 ]; then
        echo "❌ Check-in request timed out after 120 seconds"
        echo "   This usually means:"
        echo "   • Browser automation is taking too long"
        echo "   • Render free tier has limited memory (512MB)"
        echo "   • The website might be slow"
        echo ""
        echo "🔍 Check Render logs for details:"
        echo "   ./debug-render.sh"
        exit 1
    fi

    HTTP_CODE=$(echo "$CHECKIN_RESPONSE" | grep "HTTP_CODE" | cut -d: -f2)
    RESPONSE_BODY=$(echo "$CHECKIN_RESPONSE" | sed '$d')

    echo ""
    echo "Response (HTTP $HTTP_CODE):"
    echo "$RESPONSE_BODY" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE_BODY"
    echo ""

    if [ "$HTTP_CODE" = "200" ]; then
        if echo "$RESPONSE_BODY" | grep -q '"success":true\|"success": true'; then
            echo "✅ Check-in SUCCESSFUL!"
        else
            echo "⚠️  Check-in returned success=false"
            echo ""
            echo "Possible reasons:"
            echo "• Already checked in today"
            echo "• Button not found (website changed)"
            echo "• Browser automation failed"
            echo ""
            echo "Check message in response above for details"
        fi
    elif [ "$HTTP_CODE" = "500" ]; then
        echo "❌ Check-in FAILED (Internal Server Error)"
        echo ""
        echo "Check Render logs for details:"
        echo "  ./debug-render.sh"
    else
        echo "❌ Check-in FAILED (HTTP $HTTP_CODE)"
    fi
else
    echo "Skipped check-in test"
fi

echo ""
echo "🔍 Debugging Tips:"
echo "------------------"
echo "• View logs: ./debug-render.sh"
echo "• Restart service: Go to Render dashboard → Manual Deploy"
echo "• Check frontend: Open browser DevTools console"
echo "• API docs: $BACKEND_URL/docs"
echo ""
echo "📱 Quick check-in command:"
echo "curl -X POST $BACKEND_URL/api/quick-checkin \\"
echo "  -H 'x-api-key: $API_KEY'"
echo ""
