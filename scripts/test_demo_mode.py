"""
Quick test of demo mode detection
"""
import sys
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from pipeline import DetectionPipeline
import numpy as np

def main():
    print("\n" + "="*60)
    print("🚁 TESTING DEMO MODE DETECTION")
    print("="*60)
    
    # Create a test image (or load real image if available)
    test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    # Initialize pipeline with demo mode
    print("\n1. Initializing Detection Pipeline...")
    pipeline = DetectionPipeline(
        demo_mode=True,
        confidence_threshold=0.5,
        default_lat=28.6139,
        default_lon=77.2090
    )
    
    print("\n2. Processing test image...")
    results = pipeline.process_image(
        test_image,
        latitude=28.6139,
        longitude=77.2090
    )
    
    print("\n" + "="*60)
    print(f"✅ DETECTION COMPLETE: Found {len(results)} road irregularities")
    print("="*60)
    
    if results:
        print("\n📊 Detection Results:\n")
        for i, detection in enumerate(results, 1):
            print(f"Detection #{i}:")
            print(f"  🔸 Class:      {detection['class']}")
            print(f"  🔸 Severity:   {detection['severity']}")
            print(f"  🔸 Confidence: {detection['confidence']:.2%}")
            print(f"  🔸 GPS:        {detection['gps']['latitude']:.4f}, {detection['gps']['longitude']:.4f}")
            print(f"  🔸 Area:       {detection['bbox']['area']:.0f} pixels²")
            print()
        
        # Summary statistics
        severities = [d['severity'] for d in results]
        classes = [d['class'] for d in results]
        
        print("="*60)
        print("📈 SUMMARY STATISTICS")
        print("="*60)
        print(f"Total detections: {len(results)}")
        print(f"High severity:    {severities.count('high')}")
        print(f"Medium severity:  {severities.count('medium')}")
        print(f"Low severity:     {severities.count('low')}")
        print(f"\nPotholes:   {classes.count('pothole')}")
        print(f"Cracks:     {classes.count('crack')}")
        print(f"Rutting:    {classes.count('rutting')}")
        print(f"Depression: {classes.count('depression')}")
        print("="*60)
        
        print("\n✅ Demo mode is working correctly!")
        print("📝 Note: These are simulated detections for testing")
        print("📚 See MODEL_TRAINING_GUIDE.md to train a real model\n")
    else:
        print("\n⚠️  No detections found (unexpected)\n")

if __name__ == "__main__":
    main()
