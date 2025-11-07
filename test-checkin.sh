#!/bin/bash

# Test Check-in Script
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

# Test 1: Health Check
echo "1️⃣  Testing Health Endpoint..."
echo "------------------------------"
HEALTH_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" "$BACKEND_URL/")

if echo "$HEALTH_RESPONSE" | grep -q "200"; then
    echo "✅ Backend is healthy"
    echo "$HEALTH_RESPONSE" | sed '$d'
else
    echo "❌ Backend health check failed"
    echo "$HEALTH_RESPONSE"
    exit 1
fi
echo ""

# Test 2: Status Check
echo "2️⃣  Testing Status Endpoint..."
echo "------------------------------"
STATUS_RESPONSE=$(curl -s "$BACKEND_URL/api/status")
echo "$STATUS_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$STATUS_RESPONSE"
echo ""

# Test 3: Quick Check-in
echo "3️⃣  Testing Quick Check-in..."
echo "------------------------------"
echo "⚠️  This will perform an actual check-in!"
read -p "Continue? (y/N): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Sending check-in request..."
    CHECKIN_RESPONSE=$(curl -s -w "\nHTTP_CODE:%{http_code}" \
        -X POST "$BACKEND_URL/api/quick-checkin" \
        -H "x-api-key: $API_KEY" \
        -H "Content-Type: application/json")

    HTTP_CODE=$(echo "$CHECKIN_RESPONSE" | grep "HTTP_CODE" | cut -d: -f2)
    RESPONSE_BODY=$(echo "$CHECKIN_RESPONSE" | sed '$d')

    echo ""
    echo "Response:"
    echo "$RESPONSE_BODY" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE_BODY"
    echo ""

    if [ "$HTTP_CODE" = "200" ]; then
        if echo "$RESPONSE_BODY" | grep -q '"success":true'; then
            echo "✅ Check-in SUCCESSFUL!"
        else
            echo "⚠️  Check-in returned success=false"
            echo "Check the response message above for details"
        fi
    else
        echo "❌ Check-in FAILED (HTTP $HTTP_CODE)"
        echo "Check backend logs for details"
    fi
else
    echo "Skipped check-in test"
fi

echo ""
echo "🔍 Debugging Tips:"
echo "------------------"
echo "• View logs: ./debug-render.sh"
echo "• Check frontend: Open browser DevTools console"
echo "• API docs: $BACKEND_URL/docs"
echo "• Direct test: curl -X POST $BACKEND_URL/api/quick-checkin \\"
echo "              -H 'x-api-key: $API_KEY'"
echo ""
