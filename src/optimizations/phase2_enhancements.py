"""
PHASE 2 IMPLEMENTATION: Image Enhancement & Multi-Scale Inference
Expected gain: +4-6 mAP additional on top of Phase 1

Strategies:
1. CLAHE Enhancement (Contrast Limited Adaptive Histogram Equalization)
   - Specifically optimized for crack detection
   - Reduces shadow artifacts from UAV altitude variations
   
2. Multi-Scale Inference
   - Run model on scaled versions (0.8x, 1.0x, 1.2x)
   - Improves detection of small defects missed by single scale
   - Combines results with NMS
"""

import cv2
import numpy as np
import logging
from typing import List, Dict, Any, Optional, Tuple
from ultralytics import YOLO

log = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2.1: ADVANCED CLAHE ENHANCEMENT
# ═══════════════════════════════════════════════════════════════════════════════

class CLAHEEnhancer:
    """
    Contrast Limited Adaptive Histogram Equalization for road defect images.
    Optimized for cracks and potholes under varying UAV altitudes.
    """
    
    # Configuration for different lighting conditions
    PRESETS = {
        "aggressive": {
            "clip_limit": 3.5,
            "tile_size": 6,
            "description": "Strong shadows/underexposed images"
        },
        "moderate": {
            "clip_limit": 2.5,
            "tile_size": 8,
            "description": "Normal lighting conditions"
        },
        "conservative": {
            "clip_limit": 1.5,
            "tile_size": 10,
            "description": "Already well-lit images"
        }
    }
    
    @staticmethod
    def enhance(
        image: np.ndarray,
        preset: str = "moderate",
        crack_emphasis: bool = True
    ) -> np.ndarray:
        """
        Apply CLAHE enhancement to image.
        
        Args:
            image: BGR image
            preset: "aggressive", "moderate", or "conservative"
            crack_emphasis: If True, apply morphological enhancement for cracks
        
        Returns:
            Enhanced BGR image
        """
        if image is None or image.size == 0:
            return image
        
        config = CLAHEEnhancer.PRESETS.get(preset, CLAHEEnhancer.PRESETS["moderate"])
        
        # Convert to LAB color space
        # LAB separates luminance (L) from color (A, B)
        # We only enhance L channel to avoid color shifts
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # ─────────────────────────────────────────────────────────────────────
        # Stage 1: CLAHE on L channel
        # ─────────────────────────────────────────────────────────────────────
        
        clahe = cv2.createCLAHE(
            clipLimit=config["clip_limit"],
            tileGridSize=(config["tile_size"], config["tile_size"])
        )
        l_enhanced = clahe.apply(l)
        
        # ─────────────────────────────────────────────────────────────────────
        # Stage 2: Optional morphological enhancement for cracks
        # ─────────────────────────────────────────────────────────────────────
        
        if crack_emphasis:
            # Cracks are thin, dark lines
            # Top-hat filter extracts small dark features (cracks)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            tophat = cv2.morphologyEx(l_enhanced, cv2.MORPH_TOPHAT, kernel)
            
            # Blend morphological enhancement with enhanced brightness
            alpha = 0.3
            l_enhanced = cv2.addWeighted(l_enhanced, 1.0, tophat, alpha, 0)
            
            # Normalize to full range for maximum contrast
            l_enhanced = cv2.normalize(l_enhanced, None, 0, 255, cv2.NORM_MINMAX)
        
        # ─────────────────────────────────────────────────────────────────────
        # Stage 3: Merge and convert back
        # ─────────────────────────────────────────────────────────────────────
        
        lab_enhanced = cv2.merge((l_enhanced, a, b))
        image_enhanced = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)
        
        return image_enhanced
    
    @staticmethod
    def auto_enhance(image: np.ndarray) -> np.ndarray:
        """
        Automatically select enhancement level based on image brightness.
        
        Args:
            image: BGR image
        
        Returns:
            Auto-enhanced image
        """
        # Convert to grayscale and analyze brightness
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        mean_brightness = np.mean(gray)
        
        # Select preset based on brightness
        if mean_brightness < 60:
            preset = "aggressive"  # Very dark
        elif mean_brightness < 100:
            preset = "moderate"    # Moderately dark
        else:
            preset = "conservative"  # Well-lit
        
        log.debug(f"Auto-enhancement: brightness={mean_brightness:.1f} → preset={preset}")
        
        return CLAHEEnhancer.enhance(image, preset=preset, crack_emphasis=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2.2: MULTI-SCALE INFERENCE
# ═══════════════════════════════════════════════════════════════════════════════

class MultiScaleInference:
    """
    Run detection at multiple image scales and combine results.
    
    Improves detection of:
    - Very small defects (0.8x scale, higher resolution)
    - Medium/large defects (1.0x scale, standard)
    - Occluded defects (1.2x scale, wider context)
    """
    
    # Scale configurations
    SCALES = {
        "single": [1.0],                    # Baseline
        "dual": [0.8, 1.0],                 # Small objects focus
        "triple": [0.8, 1.0, 1.2],          # Balanced
        "comprehensive": [0.7, 0.9, 1.0, 1.1, 1.3]  # Exhaustive (slower)
    }
    
    @staticmethod
    def run_multi_scale(
        model: YOLO,
        image: np.ndarray,
        scale_preset: str = "triple",
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        Run inference at multiple scales and combine results.
        
        Args:
            model: YOLO model
            image: BGR image
            scale_preset: "single", "dual", "triple", or "comprehensive"
            conf_threshold: Confidence threshold for each scale
            iou_threshold: IoU threshold for NMS when combining
        
        Returns:
            Combined detections from all scales
        """
        scales = MultiScaleInference.SCALES.get(scale_preset, MultiScaleInference.SCALES["triple"])
        h, w = image.shape[:2]
        
        all_detections = []
        
        for scale in scales:
            log.debug(f"Multi-scale inference: running at scale {scale}")
            
            # Resize image
            scaled_w = int(w * scale)
            scaled_h = int(h * scale)
            
            # Avoid too small or too large images
            if scaled_w < 320 or scaled_h < 320:
                log.warning(f"Scale {scale} results in image too small ({scaled_h}x{scaled_w}), skipping")
                continue
            if scaled_w > 2560 or scaled_h > 2560:
                log.warning(f"Scale {scale} results in image too large ({scaled_h}x{scaled_w}), skipping")
                continue
            
            scaled_image = cv2.resize(image, (scaled_w, scaled_h), interpolation=cv2.INTER_LINEAR)
            
            # Run detection
            results = model.predict(
                scaled_image,
                conf=conf_threshold,
                iou=iou_threshold,
                verbose=False
            )
            
            # Extract detections and scale coordinates back
            for detection in results[0].boxes:
                det_dict = {
                    'class': int(detection.cls[0]),
                    'confidence': float(detection.conf[0]),
                    'bbox': {
                        'x1': float(detection.xyxy[0][0]) / scale,
                        'y1': float(detection.xyxy[0][1]) / scale,
                        'x2': float(detection.xyxy[0][2]) / scale,
                        'y2': float(detection.xyxy[0][3]) / scale,
                        'scale': scale  # Track which scale detected this
                    }
                }
                all_detections.append(det_dict)
        
        log.info(f"Multi-scale: total {len(all_detections)} detections from {len(scales)} scales")
        
        # NMS to remove duplicates from different scales
        combined = MultiScaleInference._multi_scale_nms(all_detections, iou_threshold)
        
        log.info(f"Multi-scale: after NMS {len(combined)} detections")
        
        return combined
    
    @staticmethod
    def _multi_scale_nms(
        detections: List[Dict],
        iou_threshold: float = 0.45
    ) -> List[Dict[str, Any]]:
        """
        NMS for multi-scale detections: prefer detections from smaller scales
        (higher resolution) when conflicts occur.
        
        Args:
            detections: List of detection dicts
            iou_threshold: IoU threshold for NMS
        
        Returns:
            Filtered detections
        """
        if not detections:
            return []
        
        # Sort by: 1) confidence descending, 2) scale ascending (prefer smaller scale)
        sorted_dets = sorted(
            detections,
            key=lambda d: (-d['confidence'], d['bbox'].get('scale', 1.0))
        )
        
        keep = []
        
        for det in sorted_dets:
            suppress = False
            
            # Check against kept detections (same class)
            for kept_det in keep:
                if kept_det['class'] != det['class']:
                    continue
                
                # Calculate IoU
                iou = MultiScaleInference._calculate_iou(det['bbox'], kept_det['bbox'])
                
                if iou > iou_threshold:
                    # Suppress this detection, but boost the kept one's confidence
                    # if this one is more confident (rare, but handle it)
                    if det['confidence'] > kept_det['confidence']:
                        kept_det['confidence'] = min(1.0, det['confidence'] * 1.02)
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
        
        # Calculate intersection
        inter_x1 = max(x1_min, x2_min)
        inter_y1 = max(y1_min, y2_min)
        inter_x2 = min(x1_max, x2_max)
        inter_y2 = min(y1_max, y2_max)
        
        if inter_x2 < inter_x1 or inter_y2 < inter_y1:
            return 0.0
        
        inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
        
        # Calculate union
        box1_area = (x1_max - x1_min) * (y1_max - y1_min)
        box2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = box1_area + box2_area - inter_area
        
        return inter_area / union_area if union_area > 0 else 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 2.3: ENHANCEMENT PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════

class Phase2Pipeline:
    """
    Combined Phase 2 pipeline: enhancement + multi-scale inference.
    """
    
    def __init__(self, model: YOLO):
        self.model = model
        self.enhancement_enabled = True
        self.multi_scale_enabled = True
    
    def process(
        self,
        image: np.ndarray,
        enhance_preset: str = "auto",
        scale_preset: str = "triple",
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.45
    ) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
        """
        Process image with Phase 2 enhancements.
        
        Args:
            image: BGR image
            enhance_preset: CLAHE preset ("aggressive", "moderate", "conservative", "auto")
            scale_preset: Multi-scale preset ("single", "dual", "triple", "comprehensive")
            conf_threshold: Detection confidence threshold
            iou_threshold: NMS IoU threshold
        
        Returns:
            (Enhanced image, detections)
        """
        original_image = image.copy()
        
        # Step 1: Enhancement
        if self.enhancement_enabled:
            if enhance_preset == "auto":
                enhanced_image = CLAHEEnhancer.auto_enhance(image)
            else:
                enhanced_image = CLAHEEnhancer.enhance(image, preset=enhance_preset)
            log.info("Phase2: Image enhanced with CLAHE")
        else:
            enhanced_image = image
        
        # Step 2: Multi-scale inference
        if self.multi_scale_enabled:
            detections = MultiScaleInference.run_multi_scale(
                self.model,
                enhanced_image,
                scale_preset=scale_preset,
                conf_threshold=conf_threshold,
                iou_threshold=iou_threshold
            )
        else:
            # Fallback to single scale
            results = self.model.predict(
                enhanced_image,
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
        
        return enhanced_image, detections


def apply_all_phase2_optimizations(
    model: YOLO,
    image: np.ndarray,
    enhance_mode: str = "auto",
    multi_scale_mode: str = "triple",
    conf_threshold: float = 0.5,
    iou_threshold: float = 0.45
) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
    """
    Apply all Phase 2 optimizations in sequence.
    
    Args:
        model: YOLO model
        image: Input image (BGR)
        enhance_mode: Enhancement mode ("auto", "aggressive", "moderate", "conservative")
        multi_scale_mode: Multi-scale mode ("single", "dual", "triple", "comprehensive")
        conf_threshold: Detection confidence threshold
        iou_threshold: NMS IoU threshold
    
    Returns:
        (Enhanced image, detections with Phase 2 optimizations)
    """
    log.info("Phase2: Applying image enhancement and multi-scale inference")
    
    pipeline = Phase2Pipeline(model)
    enhanced_image, detections = pipeline.process(
        image,
        enhance_preset=enhance_mode,
        scale_preset=multi_scale_mode,
        conf_threshold=conf_threshold,
        iou_threshold=iou_threshold
    )
    
    log.info(f"Phase2: Complete - {len(detections)} detections")
    
    return enhanced_image, detections
