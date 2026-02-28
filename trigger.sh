#!/bin/bash

# Visa Bulletin Monitor - Manual Trigger Script
# Triggers the Lambda function for testing

set -e

echo "============================================"
echo "Visa Bulletin Monitor - Manual Trigger"
echo "============================================"
echo ""

# Get the API endpoint from Terraform
API_ENDPOINT=$(terraform output -raw api_endpoint 2>/dev/null)

if [ -z "$API_ENDPOINT" ]; then
    echo "❌ Error: Could not get API endpoint from Terraform"
    echo "   Make sure you've run 'terraform apply' first"
    exit 1
fi

echo "🔗 API Endpoint: $API_ENDPOINT"
echo ""
echo "Triggering Lambda function..."
echo ""

# Trigger the Lambda via API Gateway
RESPONSE=$(curl -s -w "\n%{http_code}" "$API_ENDPOINT")
HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

echo "HTTP Status: $HTTP_CODE"
echo ""

if [ "$HTTP_CODE" -eq 200 ]; then
    echo "✅ Success! Lambda triggered."
    echo ""
    echo "Response:"
    echo "$BODY" | python3 -m json.tool 2>/dev/null || echo "$BODY"
    echo ""
    echo "📧 Check your email for notification!"
    echo "📊 View logs: aws logs tail /aws/lambda/Visa-Bulletin-Monitor --since 5m"
else
    echo "❌ Error: HTTP $HTTP_CODE"
    echo ""
    echo "Response:"
    echo "$BODY"
    exit 1
fi

echo ""
echo "============================================"
