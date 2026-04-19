"""
OPTIMIZATION ORCHESTRATOR
Master module that coordinates all optimization phases.

This module provides:
1. Unified inference API with all optimizations
2. Configuration management for all phases
3. Performance benchmarking
4. Easy switching between optimization profiles
"""

import cv2
import numpy as np
import logging
import time
import sys
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from ultralytics import YOLO

# Fix import paths
_opt_dir = Path(__file__).parent
if str(_opt_dir) not in sys.path:
    sys.path.insert(0, str(_opt_dir))

# Import all phase modules
from phase1_improvements import (
    apply_all_phase1_optimizations,
    AdaptiveConfidenceThreshold,
    GeometricFilter,
    TemporalSmoother
)
from phase2_enhancements import (
    apply_all_phase2_optimizations,
    CLAHEEnhancer,
    MultiScaleInference
)
from phase3_advanced import (
    apply_all_phase3_optimizations,
    SAHIProcessor,
    AltitudeAwareDetector
)
from phase4_temporal import (
    apply_all_phase4_optimizations,
    TemporalTracker,
    EnsembleDetector
)

log = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# OPTIMIZATION PROFILES
# ═══════════════════════════════════════════════════════════════════════════════

class OptimizationProfiles:
    """
    Predefined optimization profiles for different use cases.
    
    Each profile specifies which phases to enable and their configurations.
    """
    
    PROFILES = {
        "baseline": {
            "name": "Baseline (No optimization)",
            "description": "Standard YOLOv8 inference without optimizations",
            "phases": {},
            "expected_gain": "0%"
        },
        "fast": {
            "name": "Fast (Speed optimized)",
            "description": "Quick inference with minimal accuracy gain",
            "phases": {
                "phase1": {
                    "enabled": True,
                    "confidence_filtering": True,
                    "geometric_filtering": True,
                    "nms_tuning": True
                }
            },
            "expected_gain": "+2-3% mAP"
        },
        "balanced": {
            "name": "Balanced (Default)",
            "description": "Good balance between speed and accuracy",
            "phases": {
                "phase1": {
                    "enabled": True,
                    "confidence_filtering": True,
                    "geometric_filtering": True,
                    "nms_tuning": True
                },
                "phase2": {
                    "enabled": True,
                    "enhancement_mode": "auto",
                    "multi_scale_mode": "triple"
                }
            },
            "expected_gain": "+6-9% mAP"
        },
        "accurate": {
            "name": "Accurate (Accuracy optimized)",
            "description": "Maximum accuracy with moderate speed loss",
            "phases": {
                "phase1": {
                    "enabled": True,
                    "confidence_filtering": True,
                    "geometric_filtering": True,
                    "nms_tuning": True
                },
                "phase2": {
                    "enabled": True,
                    "enhancement_mode": "auto",
                    "multi_scale_mode": "comprehensive"
                },
                "phase3": {
                    "enabled": True,
                    "sahi_mode": "balanced",
                    "altitude_aware": False
                }
            },
            "expected_gain": "+10-15% mAP"
        },
        "exhaustive": {
            "name": "Exhaustive (Maximum accuracy)",
            "description": "All optimizations enabled, slowest but best accuracy",
            "phases": {
                "phase1": {
                    "enabled": True,
                    "confidence_filtering": True,
                    "geometric_filtering": True,
                    "nms_tuning": True
                },
                "phase2": {
                    "enabled": True,
                    "enhancement_mode": "auto",
                    "multi_scale_mode": "comprehensive"
                },
                "phase3": {
                    "enabled": True,
                    "sahi_mode": "small_objects",
                    "altitude_aware": True
                }
            },
            "expected_gain": "+13-22% mAP"
        },
        "video": {
            "name": "Video (Temporal optimization)",
            "description": "Optimized for video streams with temporal consistency",
            "phases": {
                "phase1": {
                    "enabled": True,
                    "confidence_filtering": True,
                    "geometric_filtering": True,
                    "nms_tuning": True
                },
                "phase2": {
                    "enabled": True,
                    "enhancement_mode": "moderate",
                    "multi_scale_mode": "dual"
                },
                "phase4": {
                    "enabled": True,
                    "temporal_tracking": True,
                    "max_track_age": 10,
                    "min_track_hits": 2
                }
            },
            "expected_gain": "+8-12% mAP"
        }
    }
    
    @staticmethod
    def get_profile(profile_name: str) -> Dict[str, Any]:
        """Get profile configuration by name."""
        if profile_name not in OptimizationProfiles.PROFILES:
            log.warning(f"Unknown profile '{profile_name}', using 'balanced'")
            profile_name = "balanced"
        
        return OptimizationProfiles.PROFILES[profile_name].copy()
    
    @staticmethod
    def list_profiles() -> Dict[str, str]:
        """List available profiles with descriptions."""
        return {
            name: profile["description"]
            for name, profile in OptimizationProfiles.PROFILES.items()
        }


# ═══════════════════════════════════════════════════════════════════════════════
# MASTER ORCHESTRATOR
# ═══════════════════════════════════════════════════════════════════════════════

class OptimizationOrchestrator:
    """
    Master orchestrator for all optimization phases.
    
    Provides:
    - Unified API for running optimizations
    - Profile management
    - Performance tracking
    - Easy enable/disable of specific phases
    """
    
    def __init__(
        self,
        model: YOLO,
        profile: str = "balanced",
        track_performance: bool = True
    ):
        """
        Initialize orchestrator.
        
        Args:
            model: YOLO model
            profile: Optimization profile name
            track_performance: Whether to track timing metrics
        """
        self.model = model
        self.profile = OptimizationProfiles.get_profile(profile)
        self.track_performance = track_performance
        
        # Performance tracking
        self.last_inference_time = 0
        self.phase_times = {}
        
        # Initialize optional components
        self.temporal_tracker: Optional[TemporalTracker] = None
        
        log.info(f"Orchestrator initialized with profile: {self.profile['name']}")
    
    def process_image(
        self,
        image: np.ndarray,
        frame_id: int = 0,
        altitude_meters: Optional[float] = None,
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ) -> Tuple[np.ndarray, List[Dict[str, Any]], Dict[str, float]]:
        """
        Process image through all enabled optimization phases.
        
        Args:
            image: BGR image
            frame_id: Frame number (for temporal tracking)
            altitude_meters: UAV altitude (for altitude-aware detection)
            conf_threshold: Base confidence threshold
            iou_threshold: NMS IoU threshold
        
        Returns:
            (Enhanced image, detections, timing metrics)
        """
        if self.track_performance:
            start_time = time.time()
        else:
            start_time = 0
        
        self.phase_times = {}
        enhanced_image = image.copy()
        detections = []
        
        # ─────────────────────────────────────────────────────────────────────
        # PHASE 1: Quick Wins
        # ─────────────────────────────────────────────────────────────────────
        
        if self.profile.get("phases", {}).get("phase1", {}).get("enabled", False):
            if self.track_performance:
                t_start = time.time()
            
            # Convert YOLO results to detection dicts
            results = self.model.predict(
                enhanced_image,
                conf=0.1,  # Low threshold to catch all
                iou=iou_threshold,
                verbose=False
            )
            
            detections = self._convert_yolo_results(results)
            
            # Apply Phase 1 optimizations
            detections = apply_all_phase1_optimizations(
                detections,
                enhanced_image,
                enable_temporal_smoothing=False
            )
            
            if self.track_performance:
                self.phase_times['phase1'] = time.time() - t_start
                log.debug(f"Phase1 time: {self.phase_times['phase1']*1000:.2f}ms")
        
        # ─────────────────────────────────────────────────────────────────────
        # PHASE 2: Image Enhancement & Multi-Scale
        # ─────────────────────────────────────────────────────────────────────
        
        if self.profile.get("phases", {}).get("phase2", {}).get("enabled", False):
            if self.track_performance:
                t_start = time.time()
            
            enhance_mode = self.profile["phases"]["phase2"].get("enhancement_mode", "auto")
            multi_scale_mode = self.profile["phases"]["phase2"].get("multi_scale_mode", "triple")
            
            enhanced_image, detections = apply_all_phase2_optimizations(
                self.model,
                enhanced_image,
                enhance_mode=enhance_mode,
                multi_scale_mode=multi_scale_mode,
                conf_threshold=conf_threshold,
                iou_threshold=iou_threshold
            )
            
            if self.track_performance:
                self.phase_times['phase2'] = time.time() - t_start
                log.debug(f"Phase2 time: {self.phase_times['phase2']*1000:.2f}ms")
        
        # ─────────────────────────────────────────────────────────────────────
        # PHASE 3: Advanced Inference
        # ─────────────────────────────────────────────────────────────────────
        
        if self.profile.get("phases", {}).get("phase3", {}).get("enabled", False):
            if self.track_performance:
                t_start = time.time()
            
            sahi_mode = self.profile["phases"]["phase3"].get("sahi_mode", "balanced")
            use_altitude = self.profile["phases"]["phase3"].get("altitude_aware", False)
            
            detections = apply_all_phase3_optimizations(
                self.model,
                enhanced_image,
                sahi_mode=sahi_mode,
                altitude_meters=altitude_meters if use_altitude else None,
                conf_threshold=conf_threshold,
                iou_threshold=iou_threshold
            )
            
            if self.track_performance:
                self.phase_times['phase3'] = time.time() - t_start
                log.debug(f"Phase3 time: {self.phase_times['phase3']*1000:.2f}ms")
        
        # ─────────────────────────────────────────────────────────────────────
        # PHASE 4: Temporal Consistency (Video)
        # ─────────────────────────────────────────────────────────────────────
        
        if self.profile.get("phases", {}).get("phase4", {}).get("enabled", False):
            if self.track_performance:
                t_start = time.time()
            
            # Initialize tracker on first frame
            if self.temporal_tracker is None:
                max_age = self.profile["phases"]["phase4"].get("max_track_age", 10)
                min_hits = self.profile["phases"]["phase4"].get("min_track_hits", 2)
                self.temporal_tracker = TemporalTracker(max_age=max_age, min_hits=min_hits)
            
            detections = self.temporal_tracker.update(detections, frame_id)
            
            if self.track_performance:
                self.phase_times['phase4'] = time.time() - t_start
                log.debug(f"Phase4 time: {self.phase_times['phase4']*1000:.2f}ms")
        
        # Calculate total time
        if self.track_performance:
            total_time = time.time() - start_time
            self.last_inference_time = total_time
            self.phase_times['total'] = total_time
            log.info(f"Total inference time: {total_time*1000:.2f}ms")
        
        return enhanced_image, detections, self.phase_times
    
    def process_video_stream(
        self,
        video_path: str,
        output_path: Optional[str] = None,
        altitude_meters: Optional[float] = None,
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ):
        """
        Process entire video stream with optimizations.
        
        Args:
            video_path: Path to input video
            output_path: Path to save annotated video (optional)
            altitude_meters: UAV altitude
            conf_threshold: Confidence threshold
            iou_threshold: NMS IoU threshold
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            log.error(f"Cannot open video: {video_path}")
            return
        
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        log.info(f"Video: {frame_width}x{frame_height} @ {fps}fps, {total_frames} frames")
        
        # Initialize video writer if output requested
        out = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))
        
        frame_id = 0
        
        try:
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                # Process frame
                _, detections, times = self.process_image(
                    frame,
                    frame_id=frame_id,
                    altitude_meters=altitude_meters,
                    conf_threshold=conf_threshold,
                    iou_threshold=iou_threshold
                )
                
                # Draw detections on frame
                annotated_frame = self._draw_detections(frame, detections)
                
                # Write to output
                if out:
                    out.write(annotated_frame)
                
                # Log progress
                if (frame_id + 1) % 30 == 0:
                    avg_fps = (frame_id + 1) / times['total']
                    log.info(f"Processed {frame_id + 1}/{total_frames} frames ({avg_fps:.1f} fps)")
                
                frame_id += 1
        
        finally:
            cap.release()
            if out:
                out.release()
            log.info(f"Video processing complete: {output_path if output_path else 'N/A'}")
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Get detailed performance report."""
        return {
            'profile': self.profile['name'],
            'last_inference_time_ms': self.last_inference_time * 1000,
            'phase_times_ms': {k: v*1000 for k, v in self.phase_times.items()},
            'enabled_phases': list(p for p in ['phase1', 'phase2', 'phase3', 'phase4']
                                   if self.profile.get("phases", {}).get(p, {}).get("enabled", False))
        }
    
    @staticmethod
    def _convert_yolo_results(results) -> List[Dict[str, Any]]:
        """Convert YOLO results to detection dicts."""
        detections = []
        
        for detection in results[0].boxes:
            det_dict = {
                'class': int(detection.cls[0]),
                'confidence': float(detection.conf[0]),
                'bbox': {
                    'x1': float(detection.xyxy[0][0]),
                    'y1': float(detection.xyxy[0][1]),
                    'x2': float(detection.xyxy[0][2]),
                    'y2': float(detection.xyxy[0][3]),
                }
            }
            detections.append(det_dict)
        
        return detections
    
    @staticmethod
    def _draw_detections(
        image: np.ndarray,
        detections: List[Dict],
        class_names: Optional[List[str]] = None
    ) -> np.ndarray:
        """Draw detections on image."""
        annotated = image.copy()
        
        # Default class names
        if class_names is None:
            class_names = ["pothole", "crack", "manhole"]
        
        # Color map for classes
        colors = {
            0: (0, 0, 255),      # Red for pothole
            1: (0, 255, 255),    # Cyan for crack
            2: (0, 255, 0),      # Green for manhole
        }
        
        for det in detections:
            x1 = int(det['bbox']['x1'])
            y1 = int(det['bbox']['y1'])
            x2 = int(det['bbox']['x2'])
            y2 = int(det['bbox']['y2'])
            
            class_id = det['class']
            class_name = class_names[class_id] if class_id < len(class_names) else "unknown"
            confidence = det['confidence']
            
            color = colors.get(class_id, (255, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(
                annotated,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2
            )
        
        return annotated


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def create_orchestrator(
    model_path: str,
    profile: str = "balanced",
) -> OptimizationOrchestrator:
    """
    Create an optimization orchestrator.
    
    Args:
        model_path: Path to YOLO model
        profile: Optimization profile
    
    Returns:
        OptimizationOrchestrator instance
    """
    model = YOLO(model_path)
    orchestrator = OptimizationOrchestrator(model, profile=profile)
    return orchestrator


def benchmark_profiles(
    model_path: str,
    test_image_path: str,
    num_runs: int = 5
) -> Dict[str, Dict]:
    """
    Benchmark all optimization profiles on a test image.
    
    Args:
        model_path: Path to YOLO model
        test_image_path: Path to test image
        num_runs: Number of runs per profile
    
    Returns:
        Benchmark results for each profile
    """
    results = {}
    image = cv2.imread(test_image_path)
    
    for profile_name in OptimizationProfiles.PROFILES.keys():
        orchestrator = create_orchestrator(model_path, profile=profile_name)
        
        times = []
        for _ in range(num_runs):
            _, _, timing = orchestrator.process_image(image)
            times.append(timing.get('total', 0))
        
        avg_time = np.mean(times)
        results[profile_name] = {
            'avg_time_ms': avg_time * 1000,
            'fps': 1000 / (avg_time * 1000),
            'expected_gain': OptimizationProfiles.PROFILES[profile_name]['expected_gain']
        }
    
    return results
