#!/bin/bash

# SSL Certificate Fix Script for macOS
# This script helps fix SSL certificate issues on macOS

echo "=========================================="
echo "SSL Certificate Fix for Quotex Bot"
echo "=========================================="
echo ""

# Activate venv if exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✓ Activated virtual environment"
fi

# Update certifi
echo ""
echo "Updating certifi package..."
pip install --upgrade certifi

# Get certificate path
CERT_PATH=$(python3 -c "import certifi; print(certifi.where())")
echo "✓ Certificate path: $CERT_PATH"

# Try to install certificates using Python's installer (if available)
echo ""
echo "Attempting to install certificates..."

# Try Python 3.13 installer
if [ -f "/Applications/Python 3.13/Install Certificates.command" ]; then
    echo "Running Python 3.13 certificate installer..."
    "/Applications/Python 3.13/Install Certificates.command"
elif [ -f "/Applications/Python 3.12/Install Certificates.command" ]; then
    echo "Running Python 3.12 certificate installer..."
    "/Applications/Python 3.12/Install Certificates.command"
else
    echo "⚠ Certificate installer not found in Applications folder"
    echo ""
    echo "Manual fix options:"
    echo "1. Install certificates via Python:"
    echo "   python3 -m pip install --upgrade certifi"
    echo ""
    echo "2. If using Homebrew Python, try:"
    echo "   /Applications/Python\\ 3.x/Install\\ Certificates.command"
    echo ""
    echo "3. Or set environment variable:"
    echo "   export SSL_CERT_FILE=$CERT_PATH"
    echo "   export REQUESTS_CA_BUNDLE=$CERT_PATH"
fi

echo ""
echo "=========================================="
echo "Done! If issues persist, check the README"
echo "=========================================="

