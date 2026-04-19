#!/bin/bash

# Virtual Environment Setup Script for Road Irregularity Detection System
# This script creates and activates a Python virtual environment

echo "============================================================"
echo "🚁 Road Irregularity Detection System"
echo "   Virtual Environment Setup"
echo "============================================================"
echo ""

# Check if Python 3 is installed
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Display Python version
PYTHON_VERSION=$(python3 --version)
echo "✅ Found: $PYTHON_VERSION"
echo ""

# Check if venv module is available
echo "Checking if venv module is available..."
if ! python3 -m venv --help &> /dev/null; then
    echo "❌ venv module not found. Installing..."
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        echo "On macOS, venv should be included with Python 3."
        echo "If you're using Homebrew Python, try: brew install python3"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        echo "Installing python3-venv..."
        sudo apt-get update && sudo apt-get install -y python3-venv
    fi
else
    echo "✅ venv module is available"
fi
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  Virtual environment 'venv' already exists."
    read -p "Do you want to recreate it? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf venv
        python3 -m venv venv
        echo "✅ Virtual environment recreated!"
    else
        echo "Using existing virtual environment."
    fi
else
    python3 -m venv venv
    echo "✅ Virtual environment created successfully!"
fi
echo ""

# Provide activation instructions
echo "============================================================"
echo "✅ Setup Complete!"
echo "============================================================"
echo ""
echo "📝 Next Steps:"
echo ""
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Install dependencies:"
echo "   pip install --upgrade pip"
echo "   pip install -r requirements.txt"
echo ""
echo "3. Verify installation:"
echo "   python verify_setup.py"
echo ""
echo "4. Run the system:"
echo "   python run_system.py"
echo ""
echo "============================================================"
echo ""
echo "💡 Tips:"
echo "  - Always activate the venv before running the project"
echo "  - To deactivate: type 'deactivate'"
echo "  - To activate again: source venv/bin/activate"
echo ""
echo "============================================================"
