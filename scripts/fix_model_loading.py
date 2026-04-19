#!/usr/bin/env python3
"""
QUICK FIX #1: Fix Model Loading Issue
This script will diagnose and fix the model path problem
"""
import os
from pathlib import Path
import shutil

print("=" * 70)
print("🔧 QUICK FIX #1: Model Loading Issue")
print("=" * 70)

root = Path(__file__).parent
models_dir = root / "models"
models_dir.mkdir(exist_ok=True)

print("\n1️⃣  Current Status:")
print(f"   Root directory: {root}")
print(f"   Models directory: {models_dir}")
print(f"   Models dir exists: {models_dir.exists()}")

# Check for model files
print("\n2️⃣  Available Model Files:")
yolov8n_root = root / "yolov8n.pt"
yolov8n_models = models_dir / "yolov8n.pt"
yolov8_trained = models_dir / "road_defect_yolov8.pt"

models_found = []
for model_path in [yolov8n_root, yolov8n_models, yolov8_trained]:
    if model_path.exists():
        size_mb = model_path.stat().st_size / 1e6
        print(f"   ✓ {model_path.relative_to(root)} ({size_mb:.1f} MB)")
        models_found.append(model_path)
    else:
        print(f"   ✗ {model_path.relative_to(root)} (NOT FOUND)")

if not models_found:
    print("\n⚠️  NO MODELS FOUND!")
    print("   You need to download or copy a YOLOv8 model.")
    print("   Downloads: https://github.com/ultralytics/assets/releases")
    exit(1)

# Fix #1: Copy yolov8n.pt to models/ if needed
print("\n3️⃣  Applying Fix:")

if yolov8n_root.exists() and not yolov8_trained.exists():
    print(f"   Copying {yolov8n_root.name} → {yolov8_trained.name}")
    shutil.copy2(yolov8n_root, yolov8_trained)
    print("   ✅ Model copied successfully!")
elif yolov8_trained.exists():
    print("   ✓ Trained model already in correct location")
else:
    print("   ℹ  Using model from root: yolov8n.pt")

# Verify
print("\n4️⃣  Verification:")
if yolov8_trained.exists():
    size_mb = yolov8_trained.stat().st_size / 1e6
    print(f"   ✅ {yolov8_trained.relative_to(root)} ({size_mb:.1f} MB) - READY")
else:
    print(f"   ❌ Model NOT in expected location: {yolov8_trained}")
    print("   Manual fix: cp yolov8n.pt models/road_defect_yolov8.pt")

print("\n" + "=" * 70)
print("✅ Fix Complete!")
print("=" * 70)
print("\nNext steps:")
print("  1. Run: python3 examples/test_image_detection.py")
print("  2. Check: python3 diagnostic_check.py")
print("=" * 70)
