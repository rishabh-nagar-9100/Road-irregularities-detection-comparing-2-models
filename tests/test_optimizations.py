"""
OPTIMIZATION TESTING SCRIPT
Test and benchmark all optimization strategies.

Usage:
    python test_optimizations.py
    
    # Test specific profile
    python test_optimizations.py --profile balanced
    
    # Benchmark all profiles
    python test_optimizations.py --benchmark
    
    # Process video
    python test_optimizations.py --video path/to/video.mp4 --output output.mp4
"""

import cv2
import numpy as np
import argparse
import logging
import time
from pathlib import Path
from typing import Optional, Dict, Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)

# Import optimization module
try:
    from src.optimizations.orchestrator import (
        create_orchestrator,
        OptimizationProfiles,
        benchmark_profiles
    )
except ImportError:
    log.error("Could not import optimizations module. Ensure src/ is in Python path.")
    exit(1)


# ═══════════════════════════════════════════════════════════════════════════════
# TEST FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def test_single_image(
    model_path: str,
    image_path: str,
    profile: str = "balanced",
    output_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Test optimization on a single image.
    
    Args:
        model_path: Path to YOLO model
        image_path: Path to test image
        profile: Optimization profile
        output_path: Where to save annotated image
    
    Returns:
        Results dict with detections and metrics
    """
    log.info(f"Testing single image: {image_path} with profile '{profile}'")
    
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        log.error(f"Could not load image: {image_path}")
        return {}
    
    log.info(f"Image size: {image.shape[1]}x{image.shape[0]}")
    
    # Create orchestrator
    orchestrator = create_orchestrator(model_path, profile=profile)
    
    # Process image
    enhanced_image, detections, timing = orchestrator.process_image(image)
    
    log.info(f"Detections: {len(detections)}")
    log.info(f"Processing time: {timing.get('total', 0)*1000:.2f}ms")
    
    # Print detection details
    for i, det in enumerate(detections, 1):
        class_name = ["pothole", "crack", "manhole"][det['class']]
        conf = det['confidence']
        print(f"  {i}. {class_name}: {conf:.3f}")
    
    # Draw and save if output requested
    if output_path:
        annotated = orchestrator._draw_detections(image, detections)
        cv2.imwrite(output_path, annotated)
        log.info(f"Annotated image saved to: {output_path}")
    
    # Performance report
    report = orchestrator.get_performance_report()
    
    return {
        'image_path': image_path,
        'profile': profile,
        'detections': len(detections),
        'timing': timing,
        'report': report
    }


def test_video_stream(
    model_path: str,
    video_path: str,
    profile: str = "balanced",
    output_path: Optional[str] = None,
    max_frames: Optional[int] = None
) -> Dict[str, Any]:
    """
    Test optimization on video stream.
    
    Args:
        model_path: Path to YOLO model
        video_path: Path to video file
        profile: Optimization profile
        output_path: Where to save annotated video
        max_frames: Process only first N frames
    
    Returns:
        Results dict with video metrics
    """
    log.info(f"Testing video stream: {video_path} with profile '{profile}'")
    
    # Create orchestrator
    orchestrator = create_orchestrator(model_path, profile=profile)
    
    # Process video
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        log.error(f"Could not open video: {video_path}")
        return {}
    
    # Get properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    log.info(f"Video: {frame_width}x{frame_height} @ {fps}fps, {total_frames} frames")
    
    # Initialize video writer
    out = None
    if output_path:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))
    
    frame_id = 0
    total_detections = 0
    processing_times = []
    
    try:
        while frame_id < total_frames:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            if max_frames and frame_id >= max_frames:
                break
            
            # Process frame
            _, detections, timing = orchestrator.process_image(frame, frame_id=frame_id)
            
            total_detections += len(detections)
            processing_times.append(timing.get('total', 0))
            
            # Draw and write
            annotated = orchestrator._draw_detections(frame, detections)
            if out:
                out.write(annotated)
            
            # Progress
            if (frame_id + 1) % 10 == 0:
                avg_time = np.mean(processing_times[-10:])
                fps_actual = 1 / avg_time if avg_time > 0 else 0
                log.info(f"Frame {frame_id + 1}/{total_frames}: {len(detections)} detections, "
                        f"{fps_actual:.1f} fps")
            
            frame_id += 1
    
    finally:
        cap.release()
        if out:
            out.release()
    
    avg_time = np.mean(processing_times)
    
    log.info(f"Video processing complete:")
    log.info(f"  Frames processed: {frame_id}")
    log.info(f"  Total detections: {total_detections}")
    log.info(f"  Average time: {avg_time*1000:.2f}ms")
    log.info(f"  Average FPS: {1/avg_time:.1f} fps")
    log.info(f"  Output: {output_path if output_path else 'N/A'}")
    
    return {
        'video_path': video_path,
        'profile': profile,
        'frames_processed': frame_id,
        'total_detections': total_detections,
        'avg_time_ms': avg_time * 1000,
        'fps': 1 / avg_time if avg_time > 0 else 0,
        'output': output_path
    }


def test_all_profiles(
    model_path: str,
    image_path: str
) -> Dict[str, Dict[str, Any]]:
    """
    Test all optimization profiles on same image.
    
    Args:
        model_path: Path to YOLO model
        image_path: Path to test image
    
    Returns:
        Results for all profiles
    """
    log.info("Testing all optimization profiles")
    log.info("=" * 80)
    
    results = {}
    
    for profile_name in OptimizationProfiles.PROFILES.keys():
        log.info(f"\nTesting profile: {profile_name}")
        profile_config = OptimizationProfiles.PROFILES[profile_name]
        log.info(f"  Description: {profile_config['description']}")
        log.info(f"  Expected gain: {profile_config['expected_gain']}")
        
        try:
            result = test_single_image(model_path, image_path, profile=profile_name)
            results[profile_name] = result
            
            log.info(f"  ✓ Success: {result['detections']} detections")
        except Exception as e:
            log.error(f"  ✗ Failed: {e}")
            results[profile_name] = {'error': str(e)}
    
    # Summary
    log.info("\n" + "=" * 80)
    log.info("PROFILE COMPARISON")
    log.info("=" * 80)
    
    for profile_name, result in results.items():
        if 'error' not in result:
            timing = result['timing'].get('total', 0) * 1000
            detections = result['detections']
            print(f"{profile_name:15} | {detections:3} detections | {timing:7.2f}ms")
        else:
            print(f"{profile_name:15} | ERROR: {result['error']}")
    
    return results


def benchmark_all_profiles(
    model_path: str,
    image_path: str,
    num_runs: int = 5
) -> Dict[str, Dict[str, float]]:
    """
    Benchmark all profiles.
    
    Args:
        model_path: Path to YOLO model
        image_path: Path to test image
        num_runs: Number of runs per profile
    
    Returns:
        Benchmark results
    """
    log.info(f"Benchmarking all profiles ({num_runs} runs each)")
    
    results = benchmark_profiles(model_path, image_path, num_runs=num_runs)
    
    log.info("\n" + "=" * 80)
    log.info("BENCHMARK RESULTS")
    log.info("=" * 80)
    
    print(f"{'Profile':<15} | {'Avg Time (ms)':<15} | {'FPS':<10} | {'Expected Gain':<15}")
    print("-" * 70)
    
    for profile_name, metrics in results.items():
        avg_time = metrics['avg_time_ms']
        fps = metrics['fps']
        expected_gain = metrics['expected_gain']
        print(f"{profile_name:<15} | {avg_time:>13.2f} | {fps:>8.1f} | {expected_gain:<15}")
    
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Test and benchmark optimization strategies"
    )
    
    parser.add_argument(
        "--model",
        type=str,
        default="models/road_defect_yolov8.pt",
        help="Path to YOLO model"
    )
    
    parser.add_argument(
        "--image",
        type=str,
        help="Path to test image"
    )
    
    parser.add_argument(
        "--video",
        type=str,
        help="Path to test video"
    )
    
    parser.add_argument(
        "--profile",
        type=str,
        default="balanced",
        choices=list(OptimizationProfiles.PROFILES.keys()),
        help="Optimization profile"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        help="Output path for annotated image/video"
    )
    
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Run benchmark on all profiles"
    )
    
    parser.add_argument(
        "--all-profiles",
        action="store_true",
        help="Test all profiles on single image"
    )
    
    parser.add_argument(
        "--max-frames",
        type=int,
        help="Max frames to process (for video)"
    )
    
    args = parser.parse_args()
    
    # Validate model exists
    if not Path(args.model).exists():
        log.error(f"Model not found: {args.model}")
        exit(1)
    
    # Run appropriate test
    if args.benchmark:
        if not args.image:
            log.error("--benchmark requires --image")
            exit(1)
        if not Path(args.image).exists():
            log.error(f"Image not found: {args.image}")
            exit(1)
        
        benchmark_all_profiles(args.model, args.image)
    
    elif args.all_profiles:
        if not args.image:
            log.error("--all-profiles requires --image")
            exit(1)
        if not Path(args.image).exists():
            log.error(f"Image not found: {args.image}")
            exit(1)
        
        test_all_profiles(args.model, args.image)
    
    elif args.video:
        if not Path(args.video).exists():
            log.error(f"Video not found: {args.video}")
            exit(1)
        
        test_video_stream(
            args.model,
            args.video,
            profile=args.profile,
            output_path=args.output,
            max_frames=args.max_frames
        )
    
    elif args.image:
        if not Path(args.image).exists():
            log.error(f"Image not found: {args.image}")
            exit(1)
        
        test_single_image(
            args.model,
            args.image,
            profile=args.profile,
            output_path=args.output
        )
    
    else:
        # Default: show available profiles
        log.info("Available optimization profiles:")
        log.info("=" * 80)
        
        for profile_name, description in OptimizationProfiles.list_profiles().items():
            profile_config = OptimizationProfiles.PROFILES[profile_name]
            print(f"{profile_name:15} | {description:40} | Gain: {profile_config['expected_gain']}")
        
        log.info("\nUsage examples:")
        log.info("  python test_optimizations.py --image test.jpg --profile balanced")
        log.info("  python test_optimizations.py --video video.mp4 --profile video --output out.mp4")
        log.info("  python test_optimizations.py --image test.jpg --benchmark")
        log.info("  python test_optimizations.py --image test.jpg --all-profiles")


if __name__ == "__main__":
    main()
