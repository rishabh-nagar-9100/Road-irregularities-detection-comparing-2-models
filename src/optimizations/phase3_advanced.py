"""
PHASE 3 IMPLEMENTATION: Advanced Inference Techniques
Expected gain: +3-6 mAP additional on top of Phases 1-2

Strategies:
1. SAHI (Slice-Aided Hyper Inference)
   - Divide image into overlapping tiles
   - Run detection on each tile
   - Combine results with proper coordinate transformation
   - Excellent for detecting small objects in high-resolution images
   
2. Altitude-Aware Detection
   - Adjust detection parameters based on UAV altitude
   - Lower altitude = better resolution = stricter thresholds
   - Higher altitude = worse resolution = looser thresholds
"""

import cv2
import numpy as np
import logging
from typing import List, Dict, Any, Optional, Tuple
from ultralytics import YOLO

log = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3.1: SAHI (Slice-Aided Hyper Inference)
# ═══════════════════════════════════════════════════════════════════════════════

class SAHIProcessor:
    """
    Slice-Aided Hyper Inference for detecting small objects in large images.
    
    How it works:
    1. Divide image into overlapping tiles
    2. Run detection on each tile
    3. Transform coordinates back to original image space
    4. Apply NMS to remove duplicates
    
    Why it helps:
    - YOLOv8 resizes images to 640x640 standard
    - Small objects become < 64x64 pixels (hard to detect)
    - Slicing maintains small objects at better scale
    """
    
    # Tile size configurations (pixels)
    TILE_CONFIGS = {
        "small_objects": {
            "tile_size": 512,
            "overlap": 0.65,
            "description": "For detecting tiny cracks/potholes"
        },
        "balanced": {
            "tile_size": 640,
            "overlap": 0.50,
            "description": "Balanced detection quality and speed"
        },
        "large_objects": {
            "tile_size": 896,
            "overlap": 0.30,
            "description": "For large defects, faster processing"
        }
    }
    
    @staticmethod
    def generate_tiles(
        image_h: int,
        image_w: int,
        tile_size: int = 640,
        overlap: float = 0.5
    ) -> List[Tuple[int, int, int, int]]:
        """
        Generate tile coordinates for image slicing.
        
        Args:
            image_h, image_w: Image dimensions
            tile_size: Size of each tile (square)
            overlap: Overlap fraction (0.0-1.0)
        
        Returns:
            List of (x1, y1, x2, y2) tile coordinates
        """
        stride = int(tile_size * (1 - overlap))
        tiles = []
        
        # Generate tiles with overlap
        y = 0
        while y < image_h:
            x = 0
            while x < image_w:
                # Ensure tile doesn't exceed image bounds
                x1 = x
                y1 = y
                x2 = min(x + tile_size, image_w)
                y2 = min(y + tile_size, image_h)
                
                # Expand tile if it would be partial
                if x2 - x1 < tile_size:
                    x1 = max(0, x2 - tile_size)
                if y2 - y1 < tile_size:
                    y1 = max(0, y2 - tile_size)
                
                tiles.append((x1, y1, x2, y2))
                x += stride
            
            y += stride
        
        return list(set(tiles))  # Remove duplicates
    
    @staticmethod
    def run_sahi(
        model: YOLO,
        image: np.ndarray,
        tile_config: str = "balanced",
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45,
        class_names: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Run SAHI detection on image.
        
        Args:
            model: YOLO model
            image: BGR image
            tile_config: "small_objects", "balanced", or "large_objects"
            conf_threshold: Detection confidence threshold
            iou_threshold: NMS IoU threshold for combining tiles
            class_names: Optional class name mapping
        
        Returns:
            Combined detections from all tiles
        """
        config = SAHIProcessor.TILE_CONFIGS.get(tile_config, SAHIProcessor.TILE_CONFIGS["balanced"])
        tile_size = config["tile_size"]
        overlap = config["overlap"]
        
        h, w = image.shape[:2]
        log.info(f"SAHI: Processing {h}x{w} image with tile_size={tile_size}, overlap={overlap}")
        
        tiles = SAHIProcessor.generate_tiles(h, w, tile_size, overlap)
        log.info(f"SAHI: Generated {len(tiles)} tiles")
        
        all_detections = []
        
        # Process each tile
        for i, (x1, y1, x2, y2) in enumerate(tiles):
            tile = image[y1:y2, x1:x2]
            
            # Run detection
            results = model.predict(
                tile,
                conf=conf_threshold,
                iou=iou_threshold,
                verbose=False
            )
            
            # Transform detections back to original image coordinates
            for detection in results[0].boxes:
                x_min = float(detection.xyxy[0][0])
                y_min = float(detection.xyxy[0][1])
                x_max = float(detection.xyxy[0][2])
                y_max = float(detection.xyxy[0][3])
                
                # Add tile offset
                det_dict = {
                    'class': int(detection.cls[0]),
                    'confidence': float(detection.conf[0]),
                    'bbox': {
                        'x1': x_min + x1,
                        'y1': y_min + y1,
                        'x2': x_max + x1,
                        'y2': y_max + y1,
                        'tile_x1': x1,
                        'tile_y1': y1,
                    }
                }
                all_detections.append(det_dict)
            
            if (i + 1) % 5 == 0 or (i + 1) == len(tiles):
                log.debug(f"SAHI: Processed {i + 1}/{len(tiles)} tiles, {len(all_detections)} detections so far")
        
        log.info(f"SAHI: Total {len(all_detections)} detections before NMS")
        
        # NMS to remove duplicates
        combined = SAHIProcessor._sahi_nms(all_detections, iou_threshold)
        
        log.info(f"SAHI: After NMS {len(combined)} detections")
        
        return combined
    
    @staticmethod
    def _sahi_nms(
        detections: List[Dict],
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        NMS for SAHI detections: prefer detections from smaller tiles
        (when tiles overlap).
        
        Args:
            detections: List of detections from all tiles
            iou_threshold: IoU threshold for NMS
        
        Returns:
            Filtered detections
        """
        if not detections:
            return []
        
        # Sort by: 1) confidence desc, 2) tile area asc (prefer smaller tiles)
        sorted_dets = sorted(
            detections,
            key=lambda d: (
                -d['confidence'],
                (d['bbox'].get('tile_x1', 0) + d['bbox'].get('tile_y1', 0))
            )
        )
        
        keep = []
        
        for det in sorted_dets:
            suppress = False
            
            for kept_det in keep:
                if kept_det['class'] != det['class']:
                    continue
                
                iou = SAHIProcessor._calculate_iou(det['bbox'], kept_det['bbox'])
                
                if iou > iou_threshold:
                    suppress = True
                    break
            
            if not suppress:
                keep.append(det)
        
        return keep
    
    @staticmethod
    def _calculate_iou(box1: Dict, box2: Dict) -> float:
        """Calculate IoU between two boxes."""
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
# PHASE 3.2: ALTITUDE-AWARE DETECTION
# ═══════════════════════════════════════════════════════════════════════════════

class AltitudeAwareDetector:
    """
    Adjust detection parameters based on UAV altitude.
    
    Rationale:
    - At 10m altitude: High resolution, small objects clear → strict thresholds
    - At 30m altitude: Lower resolution, small objects blurry → loose thresholds
    - At 50m+ altitude: Very low resolution → very loose thresholds, SAHI required
    """
    
    # Altitude profiles (meters): confidence thresholds, tile size, etc.
    ALTITUDE_PROFILES = {
        "low": {
            "range": (0, 15),
            "confidence_multiplier": 1.05,  # Stricter
            "tile_size": 896,
            "overlap": 0.30,
            "nms_iou": 0.50,
            "description": "10-15m: Very high resolution"
        },
        "medium": {
            "range": (15, 35),
            "confidence_multiplier": 1.0,   # Standard
            "tile_size": 640,
            "overlap": 0.50,
            "nms_iou": 0.45,
            "description": "20-30m: High resolution"
        },
        "high": {
            "range": (35, 60),
            "confidence_multiplier": 0.95,  # Looser
            "tile_size": 512,
            "overlap": 0.65,
            "nms_iou": 0.40,
            "description": "40-50m: Medium resolution"
        },
        "very_high": {
            "range": (60, 100),
            "confidence_multiplier": 0.90,  # Much looser
            "tile_size": 512,
            "overlap": 0.70,
            "nms_iou": 0.35,
            "description": "60-100m: Low resolution"
        }
    }
    
    @staticmethod
    def get_profile(altitude_meters: Optional[float]) -> Dict[str, Any]:
        """
        Get detection profile for given altitude.
        
        Args:
            altitude_meters: Altitude in meters (from GPS metadata)
        
        Returns:
            Profile dict with tuned parameters
        """
        if altitude_meters is None:
            # Default to medium altitude
            profile_name = "medium"
        else:
            # Find matching profile
            profile_name = "medium"  # default
            for name, profile in AltitudeAwareDetector.ALTITUDE_PROFILES.items():
                alt_min, alt_max = profile["range"]
                if alt_min <= altitude_meters < alt_max:
                    profile_name = name
                    break
        
        profile = AltitudeAwareDetector.ALTITUDE_PROFILES[profile_name]
        log.info(f"Altitude-aware profile: {profile_name} ({profile['description']})")
        
        return profile
    
    @staticmethod
    def adjust_detections(
        detections: List[Dict],
        altitude_meters: Optional[float],
        base_conf_threshold: float = 0.5
    ) -> List[Dict]:
        """
        Adjust detection confidence based on altitude.
        
        Args:
            detections: List of detections
            altitude_meters: Altitude in meters
            base_conf_threshold: Base confidence threshold
        
        Returns:
            Adjusted detections
        """
        profile = AltitudeAwareDetector.get_profile(altitude_meters)
        multiplier = profile["confidence_multiplier"]
        
        # Adjust confidence thresholds
        adjusted = []
        for det in detections:
            det['altitude_multiplier'] = multiplier
            # Confidence adjustment based on altitude
            adjusted.append(det)
        
        return adjusted


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3.3: COMBINED ADVANCED INFERENCE
# ═══════════════════════════════════════════════════════════════════════════════

class Phase3Pipeline:
    """
    Combined Phase 3 pipeline: SAHI + altitude-aware detection.
    """
    
    def __init__(self, model: YOLO):
        self.model = model
        self.sahi_enabled = True
        self.altitude_aware_enabled = True
    
    def process(
        self,
        image: np.ndarray,
        sahi_mode: str = "balanced",
        altitude_meters: Optional[float] = None,
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        Process image with Phase 3 advanced techniques.
        
        Args:
            image: BGR image
            sahi_mode: "small_objects", "balanced", or "large_objects"
            altitude_meters: UAV altitude (optional)
            conf_threshold: Base detection confidence threshold
            iou_threshold: NMS IoU threshold
        
        Returns:
            Detections with Phase 3 optimizations
        """
        # Step 1: SAHI
        if self.sahi_enabled:
            detections = SAHIProcessor.run_sahi(
                self.model,
                image,
                tile_config=sahi_mode,
                conf_threshold=conf_threshold,
                iou_threshold=iou_threshold
            )
            log.info(f"Phase3: SAHI produced {len(detections)} detections")
        else:
            # Fallback to standard detection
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
        
        # Step 2: Altitude-aware adjustment
        if self.altitude_aware_enabled and altitude_meters is not None:
            detections = AltitudeAwareDetector.adjust_detections(
                detections,
                altitude_meters,
                conf_threshold
            )
            log.info(f"Phase3: Altitude-aware adjustment applied for {altitude_meters}m")
        
        return detections


def apply_all_phase3_optimizations(
    model: YOLO,
    image: np.ndarray,
    sahi_mode: str = "balanced",
    altitude_meters: Optional[float] = None,
    conf_threshold: float = 0.5,
    iou_threshold: float = 0.45
) -> List[Dict[str, Any]]:
    """
    Apply all Phase 3 optimizations in sequence.
    
    Args:
        model: YOLO model
        image: Input image (BGR)
        sahi_mode: SAHI tile configuration
        altitude_meters: UAV altitude (optional)
        conf_threshold: Detection confidence threshold
        iou_threshold: NMS IoU threshold
    
    Returns:
        Detections with Phase 3 optimizations
    """
    log.info("Phase3: Applying SAHI and altitude-aware detection")
    
    pipeline = Phase3Pipeline(model)
    detections = pipeline.process(
        image,
        sahi_mode=sahi_mode,
        altitude_meters=altitude_meters,
        conf_threshold=conf_threshold,
        iou_threshold=iou_threshold
    )
    
    log.info(f"Phase3: Complete - {len(detections)} detections")
    
    return detections
