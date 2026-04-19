#!/bin/bash

# QUICK COMMANDS FOR RUNNING THE SYSTEM
# ═══════════════════════════════════════════════════════════════════════════

# Set working directory
PROJ_DIR="/Users/rishabhnagar9100/Desktop/Projects/Autonomous drone for Real-Time Object Detection/ADFRTOD"

echo "🚁 Road Irregularity Detection System - Quick Commands"
echo "═════════════════════════════════════════════════════════════════════════"

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 1: Quick System Check (5 seconds)
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run:
# cd "$PROJ_DIR" && python3 run_system_quick.py

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 2: Full System with Menu
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run:
# cd "$PROJ_DIR" && python3 scripts/run_system.py

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 3: Test with Balanced Profile (RECOMMENDED)
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run:
# cd "$PROJ_DIR" && python3 tests/test_optimizations.py --image examples/sample_road.jpg --profile balanced

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 4: Compare All Profiles
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run:
# cd "$PROJ_DIR" && python3 tests/test_optimizations.py --image examples/sample_road.jpg --all-profiles

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 5: Benchmark Performance
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run:
# cd "$PROJ_DIR" && python3 tests/test_optimizations.py --image examples/sample_road.jpg --benchmark

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 6: Process Video
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run (replace your_video.mp4):
# cd "$PROJ_DIR" && python3 tests/test_optimizations.py --video your_video.mp4 --profile balanced --output output.mp4

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND 7: Test Specific Profile
# ─────────────────────────────────────────────────────────────────────────────
# Uncomment to run:
# cd "$PROJ_DIR" && python3 -c "
# from src.optimizations import create_orchestrator
# import numpy as np, time
# orch = create_orchestrator('models/road_defect_yolov8.pt', profile='balanced')
# img = np.ones((640,640,3), dtype=np.uint8)*100
# t0=time.time()
# e,d,ti=orch.process_image(img)
# print(f'Balanced: {len(d)} detections in {(time.time()-t0)*1000:.1f}ms')
# "

# ─────────────────────────────────────────────────────────────────────────────
# READY-TO-COPY COMMANDS
# ─────────────────────────────────────────────────────────────────────────────

echo ""
echo "READY-TO-COPY COMMANDS (just uncomment the one you want):"
echo ""
echo "1. Quick check:"
echo "   cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\\ drone\\ for\\ Real-Time\\ Object\\ Detection/ADFRTOD && python3 run_system_quick.py"
echo ""
echo "2. Balanced profile (recommended):"
echo "   cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\\ drone\\ for\\ Real-Time\\ Object\\ Detection/ADFRTOD && python3 tests/test_optimizations.py --image examples/sample_road.jpg --profile balanced"
echo ""
echo "3. Full system menu:"
echo "   cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\\ drone\\ for\\ Real-Time\\ Object\\ Detection/ADFRTOD && python3 scripts/run_system.py"
echo ""
echo "4. Benchmark all:"
echo "   cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\\ drone\\ for\\ Real-Time\\ Object\\ Detection/ADFRTOD && python3 tests/test_optimizations.py --image examples/sample_road.jpg --all-profiles"
echo ""
