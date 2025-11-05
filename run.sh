#!/bin/bash

# Quotex Bot Runner Script

cd "$(dirname "$0")"

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found!"
    echo "Please run: ./setup.sh first"
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Creating from template..."
    if [ -f config_template.txt ]; then
        cp config_template.txt .env
        echo "✓ Created .env file. Please edit it with your credentials!"
        exit 1
    else
        echo "Error: config_template.txt not found!"
        exit 1
    fi
fi

# Run the bot
python3 quotex_bot.py

