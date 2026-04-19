#!/usr/bin/env python3
"""
PRACTICAL TEST GUIDE
Shows exactly how to test the detection system with real images
"""

print("""
╔════════════════════════════════════════════════════════════════════════╗
║  🚁 PRACTICAL DETECTION SYSTEM TEST                                   ║
║                                                                        ║
║  Your system is READY! This guide shows how to test it properly.      ║
╚════════════════════════════════════════════════════════════════════════╝

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 1: Get Test Images
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Your options (pick ONE):

  Option A: Download Dataset (EASIEST)
  ────────────────────────────────────
  Go to: https://www.kaggle.com/datasets/ashasharma/road-damage-detection
  
  1. Sign up (free)
  2. Download dataset
  3. Extract to data/images/
  4. Use any JPG file
  
  Or use:
  https://github.com/sekilab/RDD2020
  

  Option B: Use Your Own Images
  ─────────────────────────────
  1. Take photo of cracked/potholed road with phone camera
  2. Save as: data/images/my_road.jpg
  3. Use path below
  
  
  Option C: Find Sample Online
  ────────────────────────────
  Google Images: "road damage pothole crack"
  Save as: data/images/sample.jpg


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 2: Run Detection Test
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

METHOD 1: Basic Test (RECOMMENDED for first time)
──────────────────────────────────────────────────

python3 << 'EOF'
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd() / "src"))

from pipeline import DetectionPipeline
import cv2

print("\\n" + "="*70)
print("🔍 DETECTION TEST")
print("="*70 + "\\n")

# Initialize
print("1️⃣  Loading model...")
pipeline = DetectionPipeline()
print("   ✅ Model loaded\\n")

# Process image
image_path = "data/images/sample_road.jpg"  # ← CHANGE THIS TO YOUR IMAGE
print(f"2️⃣  Processing: {image_path}")

results = pipeline.process_image(
    image_path,
    latitude=28.6139,
    longitude=77.2090,
    visualize=False  # Set to True to see visualization
)
print(f"   ✅ Processing complete\\n")

# Display results
print("3️⃣  RESULTS:")
print("-" * 70)

if not results:
    print("   ❌ No defects detected")
    print("   ℹ️  This could mean:")
    print("      - Image has no road damage")
    print("      - Model missed it (try lower confidence threshold)")
    print("      - Image format issue")
else:
    print(f"   ✅ Found {len(results)} defects!\\n")
    
    for i, det in enumerate(results, 1):
        print(f"   Detection #{i}:")
        print(f"     └─ Type: {det['class'].upper()}")
        print(f"     └─ Confidence: {det['confidence']:.1%}")
        print(f"     └─ Severity: {det['severity'].upper()}")
        print(f"     └─ Location: ({det['gps']['latitude']:.4f}, {det['gps']['longitude']:.4f})")
        print(f"     └─ Size: {det['bbox']['area']:.0f} pixels")
        print()

# Summary
summary = pipeline.get_summary(results)
print("   SUMMARY:")
print(f"     Total: {summary['total_detections']}")
if summary['by_class']:
    print(f"     By Class: {summary['by_class']}")
print(f"     High Severity: {summary['severity_stats'].get('high', 0)}")
print(f"     Medium Severity: {summary['severity_stats'].get('medium', 0)}")
print(f"     Low Severity: {summary['severity_stats'].get('low', 0)}")

print("\\n" + "="*70 + "\\n")

EOF
```

Press ENTER after changing image_path!


METHOD 2: Visualize with Bounding Boxes
─────────────────────────────────────────

python3 << 'EOF'
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd() / "src"))

from pipeline import DetectionPipeline
import cv2

# Load image
image_path = "data/images/sample_road.jpg"  # ← CHANGE THIS
image = cv2.imread(image_path)

if image is None:
    print(f"❌ Could not load image: {image_path}")
    exit(1)

# Detect
pipeline = DetectionPipeline()
results = pipeline.process_image(image_path)

# Draw annotations
annotated = pipeline.detector.draw_detections(image.copy(), results)

# Save result
output_path = "output_annotated.jpg"
cv2.imwrite(output_path, annotated)
print(f"✅ Annotated image saved: {output_path}")

# Show statistics
print(f"✅ Found {len(results)} defects")
for det in results:
    print(f"   - {det['class']}: {det['confidence']:.1%} confidence")

EOF
```


METHOD 3: Advanced Test with Multiple Images
──────────────────────────────────────────────

python3 << 'EOF'
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd() / "src"))

from pipeline import DetectionPipeline
import cv2

pipeline = DetectionPipeline()

# Process all images in a folder
image_dir = Path("data/images")
results_summary = {"total": 0, "by_class": {}, "images": []}

for image_file in image_dir.glob("*.jpg"):
    print(f"Processing: {image_file.name}...", end=" ")
    
    try:
        results = pipeline.process_image(image_file)
        print(f"✓ {len(results)} defects")
        
        results_summary["total"] += len(results)
        for det in results:
            results_summary["by_class"][det["class"]] = \\
                results_summary["by_class"].get(det["class"], 0) + 1
        
        # Save annotated
        image = cv2.imread(str(image_file))
        annotated = pipeline.detector.draw_detections(image.copy(), results)
        output_file = image_file.parent / f"annotated_{image_file.name}"
        cv2.imwrite(str(output_file), annotated)
        
        results_summary["images"].append({"file": image_file.name, "count": len(results)})
    except Exception as e:
        print(f"✗ Error: {e}")

# Print summary
print("\\n" + "="*70)
print(f"Total Defects Found: {results_summary['total']}")
print(f"By Class: {results_summary['by_class']}")
print(f"Images Processed: {len(results_summary['images'])}")
print("="*70)

EOF
```


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 3: Interpret Results
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

If you see detections:
  ✅ Confidence: % how sure model is (0-100%)
  ✅ Severity: low/medium/high based on size & confidence
  ✅ Type: pothole, crack, or manhole
  ✅ Location: GPS coordinates (lat/lon)
  ✅ Size: bounding box area in pixels
  
  → System is WORKING! 🎉

If you see "0 detections":
  ❓ Check:
    1. Image shows real road damage? (not just asphalt)
    2. Damage visible to human eye?
    3. Image quality (not blurry)?
    
  If yes → Model might need Phase 1 optimization
  If no → Image needs actual damage


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OPTIONAL: Run Detection on Video
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

python3 << 'EOF'
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd() / "src"))

from pipeline import DetectionPipeline

pipeline = DetectionPipeline()

# Process video
video_path = "data/videos/road_video.mp4"  # ← CHANGE THIS
output_path = "output_video_annotated.mp4"

print(f"Processing video: {video_path}")
print("This may take a while depending on video length...")

results = pipeline.process_video(
    video_path,
    output_path=output_path,
    show_preview=False  # Set True to watch live
)

print(f"✅ Complete!")
print(f"✅ Output saved: {output_path}")
print(f"✅ Total detections: {sum(len(r) for r in results)}")

EOF
```


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OPTIONAL: Run Web Dashboard
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

python3 run_app.py

Then open your browser:
http://localhost:8000

Dashboard features:
  ✓ Upload images
  ✓ View detections on map
  ✓ Filter by severity
  ✓ Export results
  ✓ Real-time stats


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TROUBLESHOOTING
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Problem: "No module named 'ultralytics'"
Solution: pip install ultralytics

Problem: "Model not found"
Solution: ls models/ (should show road_defect_yolov8.pt)

Problem: "Image file not found"
Solution: Use absolute path or ensure file exists in data/images/

Problem: "CUDA out of memory"
Solution: Use CPU mode (set in config) or smaller images

Problem: "ImportError: src"
Solution: cd to project root and use: python3 << 'EOF' ... EOF

Problem: "0 detections always"
Solution: Try with dataset image, lower CONFIDENCE_THRESHOLD to 0.05


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 EXPECTED PERFORMANCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Inference Speed:
  - Single image (640x480): ~2-3ms
  - FPS: ~300-500 FPS (theoretically)
  - Practical: 10-50 FPS with I/O overhead

Accuracy (on trained dataset):
  - Overall mAP@0.5: 77.5%
  - Pothole: 71.0%
  - Crack: 69.7%
  - Manhole: 91.8%

Memory Usage:
  - Model: 6.2 MB (YOLOv8n)
  - RAM: ~200-500 MB during inference
  - No GPU required (runs on CPU)


━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ YOU'RE READY!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Next action:
  1. Get a road damage image (download or take photo)
  2. Run METHOD 1 or METHOD 2 above
  3. See detections appear! 🎉

Questions?
  - See: SYSTEM_WORKING_DIAGNOSIS.md
  - Or: docs/QUICK_START.md
  - Or: README.md

""")
