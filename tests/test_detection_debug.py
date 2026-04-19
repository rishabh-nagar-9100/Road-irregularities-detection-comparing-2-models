#!/usr/bin/env python3
"""
Debug detection on a real image to see why we're getting 0 detections.
"""
import sys
import logging
from pathlib import Path

# Set up logging to show DEBUG messages
logging.basicConfig(
    level=logging.DEBUG,
    format="%(name)s - %(levelname)s: %(message)s"
)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from detection.detector import RoadDetector
import cv2

# Test image
test_image = Path(__file__).parent / "data" / "images" / "312.jpg"

if not test_image.exists():
    print(f"❌ Test image not found: {test_image}")
    # Try to find any JPG in data/images
    data_path = Path(__file__).parent / "data" / "images"
    if data_path.exists():
        jpgs = list(data_path.glob("*.jpg"))
        if jpgs:
            test_image = jpgs[0]
            print(f"✅ Using first available image: {test_image.name}")
        else:
            print(f"❌ No JPG files found in {data_path}")
            sys.exit(1)
    else:
        print(f"❌ Directory not found: {data_path}")
        sys.exit(1)

print(f"\n🔍 Testing detection on: {test_image.name}")
print(f"   Path: {test_image}")

# Initialize detector
print("\n📦 Loading model...")
detector = RoadDetector(confidence_threshold=0.15, demo_mode=False)

# Test detection
print("\n🚀 Running detection (UAV Mode ON)...")
detections = detector.detect_image(
    test_image,
    confidence_threshold=0.15,
    uav_mode=True,
)

print(f"\n✅ Detection Complete!")
print(f"   Total detections: {len(detections)}")

if detections:
    print("\n📍 Detections found:")
    for i, det in enumerate(detections, 1):
        print(f"   {i}. {det['class']:10} | Conf: {det['confidence']:.3f} | "
              f"Area: {det['bbox']['area']:.0f}px² | AR: {det['bbox']['width']/max(1, det['bbox']['height']):.2f}")
else:
    print("\n⚠️  No detections found - checking model...")
    print(f"   Model: {detector.model_path}")
    print(f"   Demo mode: {detector.demo_mode}")
    print(f"   Classes: {detector.class_names}")
    
    # Try raw model prediction to see if model is working
    img = cv2.imread(str(test_image))
    print(f"   Image shape: {img.shape}")
    
    from ultralytics import YOLO
    model = YOLO(str(detector.model_path))
    raw_results = model.predict(img, conf=0.15, verbose=True)
    print(f"\n   Raw model output boxes: {len(raw_results[0].boxes) if raw_results[0].boxes else 0}")
