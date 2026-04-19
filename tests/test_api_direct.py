#!/usr/bin/env python3
"""
Test the API exactly as the dashboard would send it.
"""
import requests
import sys
from pathlib import Path

API_URL = "http://localhost:8000"
test_image = Path("data/images/312.jpg")

if not test_image.exists():
    print(f"❌ Test image not found: {test_image}")
    sys.exit(1)

print(f"🧪 Testing API with image: {test_image.name}")
print(f"📍 Confidence threshold: 0.15 (15%)")
print(f"🛩️  UAV Mode: ENABLED")

with open(test_image, 'rb') as f:
    files = {'file': (test_image.name, f, 'image/jpeg')}
    data = {
        'latitude': '28.6139',
        'longitude': '77.2090',
        'confidence': '0.15',  # This was missing before!
        'uav_mode': True,
        'model_mode': 'speed',
    }
    
    print(f"\n📤 POST /detect with:")
    for k, v in data.items():
        print(f"   {k}: {v}")
    
    response = requests.post(
        f"{API_URL}/detect",
        files=files,
        data=data,
        timeout=30
    )

print(f"\n📥 Response: {response.status_code}")

if response.status_code == 200:
    result = response.json()
    print(f"\n✅ SUCCESS!")
    print(f"   Detections: {len(result['detections'])}")
    print(f"   Processing time: {result['processing_ms']}ms")
    print(f"   Upload image: {result['upload_image']}")
    print(f"   Annotated image: {result['annotated_image']}")
    
    if result['detections']:
        print(f"\n📍 Detected objects:")
        for i, det in enumerate(result['detections'], 1):
            print(f"   {i}. {det['class']:10} | Conf: {det['confidence']:.3f} | Severity: {det.get('severity', 'N/A')}")
    else:
        print(f"\n⚠️  No detections found")
else:
    print(f"❌ Error: {response.text}")
    sys.exit(1)
