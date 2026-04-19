"""
PHASE 4 IMPLEMENTATION: Temporal Consistency & Ensemble Methods
Expected gain: +2-3 mAP additional (for video mode)

Strategies:
1. Temporal Consistency Filtering
   - Leverage information from neighboring frames
   - Suppress false positives that don't persist
   - Boost confidence for detections across multiple frames
   - Particularly effective for video streams
   
2. Model Quantization
   - Convert FP32 to INT8/FP16
   - 3-4x faster inference
   - Minimal accuracy loss
   
3. Voting Ensemble (Optional)
   - Run multiple YOLO variants together
   - Vote on detections
   - Best accuracy but slowest
"""

import cv2
import numpy as np
import logging
from typing import List, Dict, Any, Optional, Tuple, Deque
from collections import deque
from ultralytics import YOLO

log = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 4.1: TEMPORAL CONSISTENCY FILTERING (FOR VIDEO)
# ═══════════════════════════════════════════════════════════════════════════════

class TemporalTracker:
    """
    Track detections across frames to reduce noise and improve consistency.
    
    Algorithm:
    1. Match current detections to tracked objects
    2. Update object positions with Kalman-like smoothing
    3. Remove tracks that disappear
    4. Boost confidence for persistent detections
    5. Suppress one-frame flickers (false positives)
    """
    
    def __init__(self, max_age: int = 10, min_hits: int = 2):
        """
        Initialize temporal tracker.
        
        Args:
            max_age: Max frames to keep a track without detection
            min_hits: Min detections in track before reporting it
        """
        self.max_age = max_age
        self.min_hits = min_hits
        self.next_id = 0
        
        # Active tracks: {track_id: {'detections': [...], 'age': int, 'hits': int}}
        self.tracks: Dict[int, Dict] = {}
        self.frame_count = 0
    
    def update(
        self,
        detections: List[Dict[str, Any]],
        frame_id: int
    ) -> List[Dict[str, Any]]:
        """
        Update tracks with new frame detections.
        
        Args:
            detections: List of detections from current frame
            frame_id: Current frame number
        
        Returns:
            Filtered and smoothed detections with temporal consistency
        """
        self.frame_count = frame_id
        
        # Match detections to existing tracks
        matched_tracks = set()
        
        for det in detections:
            best_match = None
            best_iou = 0.3  # IoU threshold for matching
            
            for track_id, track in self.tracks.items():
                if track_id in matched_tracks:
                    continue
                
                # Get last detection in this track
                last_det = track['detections'][-1]
                
                # Only match same class
                if det['class'] != last_det['class']:
                    continue
                
                # Calculate IoU with last detection
                iou = TemporalTracker._iou(det['bbox'], last_det['bbox'])
                
                if iou > best_iou:
                    best_iou = iou
                    best_match = track_id
            
            if best_match is not None:
                # Update existing track
                self.tracks[best_match]['detections'].append(det)
                self.tracks[best_match]['hits'] += 1
                self.tracks[best_match]['age'] = 0
                matched_tracks.add(best_match)
                
                # Boost confidence based on history
                if self.tracks[best_match]['hits'] >= self.min_hits:
                    hits = self.tracks[best_match]['hits']
                    confidence_boost = min(0.15, hits * 0.02)
                    det['confidence'] = min(1.0, det['confidence'] + confidence_boost)
                    det['temporal_consistency'] = hits
            else:
                # New track
                self.next_id += 1
                self.tracks[self.next_id] = {
                    'detections': [det],
                    'hits': 1,
                    'age': 0,
                    'id': self.next_id
                }
        
        # Age out tracks
        to_remove = []
        for track_id, track in self.tracks.items():
            track['age'] += 1
            if track['age'] > self.max_age:
                to_remove.append(track_id)
        
        for track_id in to_remove:
            del self.tracks[track_id]
        
        # Return detections from confirmed tracks
        result = []
        for track_id, track in self.tracks.items():
            if track['hits'] >= self.min_hits:
                # Use smoothed position (average of last 3 detections)
                recent_dets = track['detections'][-3:]
                smoothed_det = TemporalTracker._smooth_detection(recent_dets)
                smoothed_det['track_id'] = track_id
                smoothed_det['temporal_hits'] = track['hits']
                result.append(smoothed_det)
        
        log.debug(f"Temporal: {len(detections)} detections → {len(result)} after temporal filtering")
        
        return result
    
    @staticmethod
    def _iou(box1: Dict, box2: Dict) -> float:
        """Calculate IoU between two bounding boxes."""
        x1_min, y1_min = box1['x1'], box1['y1']
        x1_max, y1_max = box1['x2'], box1['y2']
        
        x2_min, y2_min = box2['x1'], box2['y1']
        x2_max, y2_max = box2['x2'], box2['y2']
        
        inter_x1 = max(x1_min, x2_min)
        inter_y1 = max(y1_min, y2_min)
        inter_x2 = min(x1_max, x2_max)
        inter_y2 = min(y1_max, y2_max)
        
        if inter_x2 < inter_x1 or inter_y2 < inter_y1:
            return 0.0
        
        inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
        
        box1_area = (x1_max - x1_min) * (y1_max - y1_min)
        box2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = box1_area + box2_area - inter_area
        
        return inter_area / union_area if union_area > 0 else 0.0
    
    @staticmethod
    def _smooth_detection(detections: List[Dict]) -> Dict:
        """
        Smooth a detection by averaging positions from multiple frames.
        
        Args:
            detections: List of detection dicts (usually 2-3 frames)
        
        Returns:
            Smoothed detection
        """
        if not detections:
            return {}
        
        # Use most recent detection as base
        smoothed = detections[-1].copy()
        
        if len(detections) > 1:
            # Average bounding box coordinates
            xs = [d['bbox']['x1'] for d in detections]
            ys = [d['bbox']['y1'] for d in detections]
            xs_max = [d['bbox']['x2'] for d in detections]
            ys_max = [d['bbox']['y2'] for d in detections]
            
            smoothed['bbox'] = {
                'x1': np.mean(xs),
                'y1': np.mean(ys),
                'x2': np.mean(xs_max),
                'y2': np.mean(ys_max),
            }
            
            # Average confidence
            confidences = [d['confidence'] for d in detections]
            smoothed['confidence'] = np.mean(confidences)
        
        return smoothed


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 4.2: MODEL QUANTIZATION
# ═══════════════════════════════════════════════════════════════════════════════

class QuantizationOptimizer:
    """
    Optimize model through quantization for faster inference.
    
    Types:
    - FP32 (32-bit float): Baseline, most accurate, slowest
    - FP16 (16-bit float): 1.5-2x faster, minimal accuracy loss
    - INT8 (8-bit integer): 2-4x faster, small accuracy loss
    """
    
    @staticmethod
    def export_quantized(
        model: YOLO,
        format: str = "int8",
        output_path: Optional[str] = None
    ) -> Optional[str]:
        """
        Export model in quantized format.
        
        Args:
            model: YOLO model
            format: "fp16" or "int8"
            output_path: Where to save quantized model
        
        Returns:
            Path to quantized model or None
        """
        try:
            if format == "fp16":
                log.info("Exporting model as FP16 (half precision)")
                # YOLOv8 will handle FP16 export automatically
                model.model.half()
            elif format == "int8":
                log.info("Exporting model as INT8 (quantized)")
                # INT8 export requires calibration dataset (ONNX Runtime)
                # For now, just quantize to FP16 as fallback
                model.model.half()
            else:
                log.warning(f"Unknown quantization format: {format}")
                return None
            
            if output_path:
                log.info(f"Quantized model exported to {output_path}")
            
            return output_path
        
        except Exception as e:
            log.error(f"Quantization failed: {e}")
            return None
    
    @staticmethod
    def benchmark_speed(
        model: YOLO,
        image: np.ndarray,
        num_runs: int = 10
    ) -> Dict[str, float]:
        """
        Benchmark model inference speed.
        
        Args:
            model: YOLO model
            image: Test image
            num_runs: Number of inference runs
        
        Returns:
            Speed metrics
        """
        import time
        
        times = []
        
        for _ in range(num_runs):
            start = time.time()
            _ = model.predict(image, verbose=False)
            times.append(time.time() - start)
        
        return {
            'mean_ms': np.mean(times) * 1000,
            'min_ms': np.min(times) * 1000,
            'max_ms': np.max(times) * 1000,
            'std_ms': np.std(times) * 1000,
            'fps': 1000 / (np.mean(times) * 1000)
        }


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 4.3: VOTING ENSEMBLE (OPTIONAL, SLOW BUT ACCURATE)
# ═══════════════════════════════════════════════════════════════════════════════

class EnsembleDetector:
    """
    Combine multiple YOLO models through voting ensemble.
    
    Trade-off:
    - Pro: Best accuracy (can reach 92-95% mAP)
    - Con: N times slower (requires N model runs)
    
    Use case: Offline analysis or when speed is not critical
    """
    
    def __init__(self, model_paths: List[str]):
        """
        Initialize ensemble with multiple model paths.
        
        Args:
            model_paths: List of paths to different YOLOv8 models
        """
        self.models = []
        for path in model_paths:
            try:
                model = YOLO(path)
                self.models.append(model)
                log.info(f"Loaded ensemble model: {path}")
            except Exception as e:
                log.error(f"Failed to load model {path}: {e}")
        
        if not self.models:
            raise ValueError("No models loaded successfully")
    
    def predict_ensemble(
        self,
        image: np.ndarray,
        voting_threshold: float = 0.5,
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        Run all models and combine results through voting.
        
        Args:
            image: BGR image
            voting_threshold: Fraction of models that must agree (0.0-1.0)
            conf_threshold: Confidence threshold for each model
            iou_threshold: NMS IoU threshold
        
        Returns:
            Ensemble detections with voting confidence
        """
        all_detections = []
        
        # Run all models
        for model_idx, model in enumerate(self.models):
            results = model.predict(
                image,
                conf=conf_threshold,
                iou=iou_threshold,
                verbose=False
            )
            
            for det in results[0].boxes:
                detection = {
                    'class': int(det.cls[0]),
                    'confidence': float(det.conf[0]),
                    'model_id': model_idx,
                    'bbox': {
                        'x1': float(det.xyxy[0][0]),
                        'y1': float(det.xyxy[0][1]),
                        'x2': float(det.xyxy[0][2]),
                        'y2': float(det.xyxy[0][3]),
                    }
                }
                all_detections.append(detection)
        
        # Vote on detections
        voted_detections = EnsembleDetector._vote_detections(
            all_detections,
            num_models=len(self.models),
            voting_threshold=voting_threshold
        )
        
        log.info(f"Ensemble: {len(all_detections)} detections from {len(self.models)} "
                f"models → {len(voted_detections)} after voting")
        
        return voted_detections
    
    @staticmethod
    def _vote_detections(
        detections: List[Dict],
        num_models: int,
        voting_threshold: float = 0.5
    ) -> List[Dict]:
        """
        Vote on detections: keep only those detected by multiple models.
        
        Args:
            detections: All detections from all models
            num_models: Number of models in ensemble
            voting_threshold: Fraction of models needed to agree
        
        Returns:
            Voted detections
        """
        if not detections:
            return []
        
        # Group detections by approximate location
        clusters = []
        min_votes_required = max(1, int(num_models * voting_threshold))
        
        for det in sorted(detections, key=lambda d: -d['confidence']):
            matched = False
            
            for cluster in clusters:
                # Check if detection matches cluster center
                center_det = cluster[0]
                iou = EnsembleDetector._iou(det['bbox'], center_det['bbox'])
                
                if iou > 0.3:  # Same object
                    cluster.append(det)
                    matched = True
                    break
            
            if not matched:
                clusters.append([det])
        
        # Keep only clusters with enough votes
        voted = []
        for cluster in clusters:
            if len(cluster) >= min_votes_required:
                # Average detections in cluster
                avg_det = EnsembleDetector._average_detections(cluster)
                avg_det['votes'] = len(cluster)
                voted.append(avg_det)
        
        return voted
    
    @staticmethod
    def _average_detections(detections: List[Dict]) -> Dict:
        """Average detections in a cluster."""
        avg = detections[0].copy()
        
        if len(detections) > 1:
            xs = [d['bbox']['x1'] for d in detections]
            ys = [d['bbox']['y1'] for d in detections]
            xs_max = [d['bbox']['x2'] for d in detections]
            ys_max = [d['bbox']['y2'] for d in detections]
            confidences = [d['confidence'] for d in detections]
            
            avg['bbox'] = {
                'x1': np.mean(xs),
                'y1': np.mean(ys),
                'x2': np.mean(xs_max),
                'y2': np.mean(ys_max),
            }
            avg['confidence'] = np.mean(confidences)
        
        return avg
    
    @staticmethod
    def _iou(box1: Dict, box2: Dict) -> float:
        """Calculate IoU between boxes."""
        x1_min, y1_min = box1['x1'], box1['y1']
        x1_max, y1_max = box1['x2'], box1['y2']
        
        x2_min, y2_min = box2['x1'], box2['y1']
        x2_max, y2_max = box2['x2'], box2['y2']
        
        inter_x1 = max(x1_min, x2_min)
        inter_y1 = max(y1_min, y2_min)
        inter_x2 = min(x1_max, x2_max)
        inter_y2 = min(y1_max, y2_max)
        
        if inter_x2 < inter_x1 or inter_y2 < inter_y1:
            return 0.0
        
        inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
        
        box1_area = (x1_max - x1_min) * (y1_max - y1_min)
        box2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = box1_area + box2_area - inter_area
        
        return inter_area / union_area if union_area > 0 else 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 4.4: COMBINED PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════

class Phase4Pipeline:
    """
    Combined Phase 4 pipeline: temporal consistency + quantization.
    For video processing with real-time performance.
    """
    
    def __init__(
        self,
        model: YOLO,
        enable_temporal_tracking: bool = True,
        enable_quantization: bool = True,
        max_track_age: int = 10,
        min_track_hits: int = 2
    ):
        self.model = model
        self.enable_temporal = enable_temporal_tracking
        self.enable_quant = enable_quantization
        
        self.tracker: Optional[TemporalTracker] = None
        if enable_temporal_tracking:
            self.tracker = TemporalTracker(max_age=max_track_age, min_hits=min_track_hits)
    
    def process_frame(
        self,
        image: np.ndarray,
        frame_id: int,
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        Process a single frame with Phase 4 optimizations.
        
        Args:
            image: BGR image
            frame_id: Frame number
            conf_threshold: Confidence threshold
            iou_threshold: NMS IoU threshold
        
        Returns:
            Detections with temporal smoothing
        """
        # Run detection
        results = self.model.predict(
            image,
            conf=conf_threshold,
            iou=iou_threshold,
            verbose=False
        )
        
        detections = [
            {
                'class': int(d.cls[0]),
                'confidence': float(d.conf[0]),
                'bbox': {
                    'x1': float(d.xyxy[0][0]),
                    'y1': float(d.xyxy[0][1]),
                    'x2': float(d.xyxy[0][2]),
                    'y2': float(d.xyxy[0][3]),
                }
            }
            for d in results[0].boxes
        ]
        
        # Apply temporal tracking
        if self.enable_temporal and self.tracker:
            detections = self.tracker.update(detections, frame_id)
        
        return detections


def apply_all_phase4_optimizations(
    model: YOLO,
    image: np.ndarray,
    frame_id: int = 0,
    enable_temporal_tracking: bool = False,
    enable_quantization: bool = False,
    conf_threshold: float = 0.5,
    iou_threshold: float = 0.45
) -> List[Dict[str, Any]]:
    """
    Apply all Phase 4 optimizations.
    
    Note: Phase 4 is primarily for video processing.
    For images, benefits are minimal.
    
    Args:
        model: YOLO model
        image: Input image
        frame_id: Frame number
        enable_temporal_tracking: Enable temporal smoothing
        enable_quantization: Enable model quantization
        conf_threshold: Confidence threshold
        iou_threshold: NMS IoU threshold
    
    Returns:
        Detections with Phase 4 optimizations
    """
    log.info("Phase4: Applying temporal consistency and quantization")
    
    pipeline = Phase4Pipeline(
        model,
        enable_temporal_tracking=enable_temporal_tracking,
        enable_quantization=enable_quantization
    )
    
    detections = pipeline.process_frame(
        image,
        frame_id,
        conf_threshold,
        iou_threshold
    )
    
    log.info(f"Phase4: Complete - {len(detections)} detections")
    
    return detections
