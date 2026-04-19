"""
Example script to test the detection pipeline
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pipeline import DetectionPipeline
import json


def test_pipeline():
    """Test the complete detection pipeline"""
    print("=" * 60)
    print("Testing Road Irregularity Detection Pipeline")
    print("=" * 60)
    
    # Initialize pipeline
    print("\n1. Initializing pipeline...")
    pipeline = DetectionPipeline(
        confidence_threshold=0.5,
        default_lat=28.6139,
        default_lon=77.2090
    )
    print("✅ Pipeline initialized successfully!")
    
    # Test with sample detection data
    print("\n2. Testing severity estimation...")
    test_detections = [
        {
            "class": "pothole",
            "class_id": 0,
            "confidence": 0.91,
            "bbox": {
                "x1": 100,
                "y1": 100,
                "x2": 250,
                "y2": 250,
                "width": 150,
                "height": 150,
                "area": 22500
            }
        },
        {
            "class": "crack",
            "class_id": 1,
            "confidence": 0.65,
            "bbox": {
                "x1": 300,
                "y1": 200,
                "x2": 350,
                "y2": 250,
                "width": 50,
                "height": 50,
                "area": 2500
            }
        }
    ]
    
    # Add severity
    detections_with_severity = pipeline.severity_estimator.estimate_batch(test_detections)
    print(f"✅ Added severity to {len(detections_with_severity)} detections")
    
    # Add GPS tags
    print("\n3. Testing GPS tagging...")
    final_results = pipeline.geotagger.add_gps_batch(
        detections_with_severity,
        latitude=28.6139,
        longitude=77.2090
    )
    print(f"✅ Added GPS tags to {len(final_results)} detections")
    
    # Display results
    print("\n4. Detection Results:")
    print("-" * 60)
    for i, det in enumerate(final_results, 1):
        print(f"\nDetection #{i}:")
        print(f"  Class: {det['class']}")
        print(f"  Confidence: {det['confidence']:.2%}")
        print(f"  Severity: {det['severity'].upper()}")
        print(f"  GPS: {det['gps']['latitude']:.4f}, {det['gps']['longitude']:.4f}")
        print(f"  Area: {det['bbox']['area']:.0f} pixels")
        print(f"  Timestamp: {det['timestamp']}")
    
    # Get summary
    print("\n5. Summary Statistics:")
    print("-" * 60)
    summary = pipeline.get_summary(final_results)
    print(f"Total Detections: {summary['total_detections']}")
    print(f"By Class: {summary['by_class']}")
    print(f"Severity Stats: {summary['severity_stats']}")
    
    # Save results to JSON
    output_file = Path(__file__).parent / "test_results.json"
    with open(output_file, 'w') as f:
        json.dump(final_results, f, indent=2)
    print(f"\n✅ Results saved to: {output_file}")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed successfully!")
    print("=" * 60)
    
    return final_results


if __name__ == "__main__":
    try:
        results = test_pipeline()
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
