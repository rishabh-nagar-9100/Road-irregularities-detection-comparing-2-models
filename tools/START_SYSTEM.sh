#!/bin/bash

# Quick start script for the full Road Irregularity Detection System
# This runs the complete system with frontend (dashboard) and backend (API)

PROJ_DIR="/Users/rishabhnagar9100/Desktop/Projects/Autonomous drone for Real-Time Object Detection/ADFRTOD"

echo "🚁 Starting Road Irregularity Detection System..."
echo "=================================================="
echo ""
echo "Navigating to project directory..."
cd "$PROJ_DIR"

echo "Activating virtual environment..."
source venv/bin/activate

echo ""
echo "=================================================="
echo "Starting system (Frontend + Backend)..."
echo "=================================================="
echo ""
echo "After the system starts:"
echo "  1. API will be available at: http://localhost:8000"
echo "  2. API Docs at: http://localhost:8000/docs"
echo "  3. Dashboard will open in your browser"
echo ""
echo "To stop: Press Ctrl+C"
echo ""
echo "=================================================="
echo ""

# Run with option 1 to start complete system
echo "1" | python3 scripts/run_system.py

