#!/bin/bash

# Installation script for Road Irregularity Detection System

echo "============================================================"
echo "🚁 Road Irregularity Detection System - Installation"
echo "============================================================"

# Check Python version
echo ""
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p data/images
mkdir -p data/videos
mkdir -p models
mkdir -p results
mkdir -p datasets

# Copy .env.example to .env if not exists
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file..."
    cp .env.example .env
fi

echo ""
echo "============================================================"
echo "✅ Installation Complete!"
echo "============================================================"
echo ""
echo "📝 Next Steps:"
echo ""
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Run the system:"
echo "   python run_system.py"
echo ""
echo "3. Or start components individually:"
echo "   python src/api/main.py        # Start API server"
echo "   open dashboard/index.html      # Open dashboard"
echo ""
echo "4. Check the QUICK_START.md guide for more details"
echo ""
echo "============================================================"
