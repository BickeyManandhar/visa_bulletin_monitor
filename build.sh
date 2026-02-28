#!/bin/bash
# Visa Bulletin Monitor - Build Script (Linux/Mac)

set -e

echo "============================================"
echo "Building Visa Bulletin Monitor"
echo "============================================"
echo ""

# Clean up
echo "Cleaning up old builds..."
rm -f lambda_function.zip lambda_layer.zip
rm -rf python

# Build Lambda Layer
echo ""
echo "Building Lambda Layer..."
mkdir -p python
python3 -m pip install -r requirements.txt --target python --upgrade --no-user --no-warn-script-location
zip -r lambda_layer.zip python/
rm -rf python/
echo "✓ Lambda Layer created: lambda_layer.zip"

# Build Lambda Function
echo ""
echo "Building Lambda Function..."
zip lambda_function.zip lambda_function.py
echo "✓ Lambda Function created: lambda_function.zip"

echo ""
echo "============================================"
echo "Build completed successfully!"
echo "============================================"
echo ""
echo "Next steps:"
echo "  1. terraform init"
echo "  2. terraform apply"
echo ""