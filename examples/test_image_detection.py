"""
Example: Detect road irregularities in an image
"""
import sys
from pathlib import Path
import cv2
import numpy as np

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pipeline import DetectionPipeline


def create_sample_image():
    """Create a sample image for testing"""
    # Create a simple road image (gray asphalt)
    img = np.ones((640, 640, 3), dtype=np.uint8) * 100
    
    # Add some texture
    noise = np.random.randint(0, 30, (640, 640, 3), dtype=np.uint8)
    img = cv2.add(img, noise)
    
    # Draw some road markings
    cv2.line(img, (320, 0), (320, 640), (255, 255, 255), 5)
    
    # Save sample image
    output_path = Path(__file__).parent / "sample_road.jpg"
    cv2.imwrite(str(output_path), img)
    
    return str(output_path)


def main():
    """Main function to test image detection"""
    print("=" * 60)
    print("🚁 Road Irregularity Detection - Image Test")
    print("=" * 60)
    
    # Initialize pipeline
    print("\nInitializing detection pipeline...")
    pipeline = DetectionPipeline()
    print("✅ Pipeline ready!")
    
    # Create or use sample image
    print("\nCreating sample image...")
    image_path = create_sample_image()
    print(f"✅ Sample image created: {image_path}")
    
    # Process image
    print("\nProcessing image...")
    print("Note: Since this is a synthetic image without real road damage,")
    print("the model may not detect anything. Try with real UAV images!")
    
    results = pipeline.process_image(
        image_path,
        latitude=28.6139,
        longitude=77.2090,
        visualize=False  # Set to True to see visualization
    )
    
    # Display results
    print("\n" + "=" * 60)
    print("DETECTION RESULTS")
    print("=" * 60)
    
    if not results:
        print("\n❌ No detections found.")
        print("\nTo test with real detections:")
        print("1. Download a road damage dataset (RDD2020, COCO, etc.)")
        print("2. Or capture real UAV images of damaged roads")
        print("3. Update image_path to point to your image")
    else:
        print(f"\n✅ Found {len(results)} detections!\n")
        
        for i, det in enumerate(results, 1):
            print(f"Detection #{i}:")
            print(f"  Type: {det['class'].upper()}")
            print(f"  Severity: {det['severity'].upper()}")
            print(f"  Confidence: {det['confidence']:.2%}")
            print(f"  Location: {det['gps']['latitude']:.4f}, {det['gps']['longitude']:.4f}")
            print(f"  Area: {det['bbox']['area']:.0f} pixels")
            print(f"  Timestamp: {det['timestamp']}")
            print()
        
        # Summary
        summary = pipeline.get_summary(results)
        print("Summary:")
        print(f"  Total: {summary['total_detections']}")
        print(f"  By Class: {summary['by_class']}")
        print(f"  High Severity: {summary['severity_stats']['high']}")
        print(f"  Medium Severity: {summary['severity_stats']['medium']}")
        print(f"  Low Severity: {summary['severity_stats']['low']}")
    
    print("\n" + "=" * 60)
    print("💡 Tips:")
    print("  - Use real road damage images for better results")
    print("  - Adjust confidence_threshold if needed")
    print("  - Check examples/train_custom_model.py to train on your data")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
