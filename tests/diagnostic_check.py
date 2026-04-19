#!/usr/bin/env python3
"""
Diagnostic script to check why detections aren't appearing
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

import os
import cv2
import numpy as np

print("=" * 70)
print("🔍 DIAGNOSTIC CHECK - Detection System")
print("=" * 70)

# Check 1: Environment variables
print("\n1️⃣  Environment Variables:")
print(f"   DEMO_MODE: {os.getenv('DEMO_MODE', 'NOT SET')}")
print(f"   MODEL_PATH: {os.getenv('MODEL_PATH', 'NOT SET')}")
print(f"   UAV_MODE: {os.getenv('UAV_MODE', 'NOT SET')}")
print(f"   CONFIDENCE_THRESHOLD: {os.getenv('CONFIDENCE_THRESHOLD', 'NOT SET')}")

# Check 2: Model files
print("\n2️⃣  Model Files:")
root = Path(__file__).parent
models_dir = root / "models"
print(f"   Models directory: {models_dir}")
print(f"   Exists: {models_dir.exists()}")
if models_dir.exists():
    for f in models_dir.glob("*.pt"):
        size_mb = f.stat().st_size / 1e6
        print(f"   ✓ {f.name} ({size_mb:.1f} MB)")
else:
    print("   ❌ Models directory NOT found!")

# Check 3: Configuration
print("\n3️⃣  Configuration:")
from config import (
    DEMO_MODE, MODEL_PATH, CONFIDENCE_THRESHOLD, 
    SAHI_TILE_SIZE, SAHI_OVERLAP, CLASS_NAMES,
    UAV_MODE, YOLO_MODELS, DEFAULT_MODEL_MODE
)
print(f"   DEMO_MODE: {DEMO_MODE}")
print(f"   MODEL_PATH: {MODEL_PATH}")
print(f"   Model exists: {Path(MODEL_PATH).exists()}")
print(f"   CONFIDENCE_THRESHOLD: {CONFIDENCE_THRESHOLD}")
print(f"   SAHI_TILE_SIZE: {SAHI_TILE_SIZE}")
print(f"   SAHI_OVERLAP: {SAHI_OVERLAP}")
print(f"   UAV_MODE: {UAV_MODE}")
print(f"   DEFAULT_MODEL_MODE: {DEFAULT_MODEL_MODE}")
print(f"   CLASS_NAMES: {CLASS_NAMES}")
print(f"   YOLO_MODELS: {YOLO_MODELS}")

# Check 4: Try importing detector
print("\n4️⃣  Import Check:")
try:
    from detection.detector import RoadDetector
    print("   ✓ RoadDetector imported successfully")
    
    # Check 5: Try loading model
    print("\n5️⃣  Model Loading:")
    try:
        detector = RoadDetector()
        print(f"   ✓ Detector initialized")
        print(f"   ✓ Model type: {type(detector.model)}")
        print(f"   ✓ Class names from model: {detector.class_names}")
        
        # Check 6: Test image processing
        print("\n6️⃣  Test Image Processing:")
        test_img = np.random.randint(0, 255, (640, 480, 3), dtype=np.uint8)
        cv2.putText(test_img, "TEST", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        print(f"   Test image shape: {test_img.shape}")
        print("   Running detection...")
        detections = detector.detect_image(test_img, visualize=False)
        print(f"   ✓ Detection complete: {len(detections)} objects found")
        
        if detections:
            print("\n   Sample detection:")
            d = detections[0]
            print(f"     Class: {d['class']}")
            print(f"     Confidence: {d['confidence']:.2f}")
            print(f"     BBox Area: {d['bbox']['area']:.0f}")
        else:
            print("   ⚠️  No detections (this is expected for random noise)")
        
    except Exception as e:
        print(f"   ❌ Error initializing detector: {e}")
        import traceback
        traceback.print_exc()
        
except ImportError as e:
    print(f"   ❌ Failed to import RoadDetector: {e}")

print("\n" + "=" * 70)
print("📋 SUMMARY:")
print("=" * 70)
print("\n✅ If all checks pass:")
print("   - The detection system is working")
print("   - Try running: python3 examples/test_image_detection.py")
print("\n⚠️  If DEMO_MODE = True:")
print("   - Create .env file with: DEMO_MODE=false")
print("   - Or run: export DEMO_MODE=false")
print("\n❌ If model loading fails:")
print("   - Check that model files exist in models/")
print("   - Download from: https://github.com/ultralytics/yolov5 or yolov8")
print("\n" + "=" * 70)
