"""
PHASE 1 IMPLEMENTATION: Software-Only Accuracy Improvements
No retraining required. Expected gain: +0.05-0.08 mAP

These are drop-in replacements for existing methods.
"""

import cv2
import numpy as np
import logging
from typing import Dict, Any, List, Optional

log = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.1: CLASS-AWARE GEOMETRIC FILTERING
# ═══════════════════════════════════════════════════════════════════════════════

class GeometricFilter:
    """Physics-based filtering for road defects."""
    
    # Class-specific aspect ratio ranges (WIDTH/HEIGHT)
    ASPECT_RATIO_RANGES = {
        "pothole": (0.5, 3.0),      # Roughly circular
        "crack": (1.5, 25.0),        # Elongated, thin
        "manhole": (0.6, 1.8),       # Circular covers
    }
    
    # Minimum area (pixels²) by class
    MIN_AREAS = {
        "pothole": 50,
        "crack": 30,                 # Smaller threshold for thin cracks
        "manhole": 80,
    }
    
    @staticmethod
    def is_valid_detection(detection: Dict[str, Any]) -> bool:
        """
        Apply physics-based filtering rules.
        
        Args:
            detection: Dict with keys: class, bbox (with width/height/area)
        
        Returns:
            True if detection passes all filters
        """
        class_name = detection.get("class", "unknown").lower()
        bbox = detection.get("bbox", {})
        
        width = bbox.get("width", 0)
        height = bbox.get("height", 0)
        area = bbox.get("area", 0)
        
        if width <= 0 or height <= 0 or area <= 0:
            return False
        
        # Rule 1: Aspect ratio check (class-specific)
        aspect_ratio = width / height if height > 0 else 0
        ar_min, ar_max = GeometricFilter.ASPECT_RATIO_RANGES.get(
            class_name, (0.3, 10.0)
        )
        
        if not (ar_min <= aspect_ratio <= ar_max):
            log.debug(
                f"{class_name} aspect ratio {aspect_ratio:.2f} "
                f"outside range [{ar_min}, {ar_max}]"
            )
            return False
        
        # Rule 2: Minimum area check (class-specific)
        min_area = GeometricFilter.MIN_AREAS.get(class_name, 50)
        if area < min_area:
            log.debug(f"{class_name} area {area} < {min_area}")
            return False
        
        return True


# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.2: CRACK-AWARE CLAHE ENHANCEMENT
# ═══════════════════════════════════════════════════════════════════════════════

class CrackEnhancedCLAHE:
    """
    Dual-stage CLAHE designed specifically for crack detection.
    Stage 1: Aggressive shadow recovery
    Stage 2: Morphological edge enhancement
    """
    
    @staticmethod
    def enhance_for_cracks(image: np.ndarray) -> np.ndarray:
        """
        Enhance image specifically to improve crack visibility.
        
        Args:
            image: BGR image
            
        Returns:
            Enhanced BGR image
        """
        if image is None:
            return image
        
        # Convert to LAB (better for shadow/highlight processing)
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # ─────────────────────────────────────────────────────────────────────
        # STAGE 1: Aggressive shadow recovery using CLAHE
        # ─────────────────────────────────────────────────────────────────────
        
        # Use tighter tiles (6x6 instead of 8x8) for better local contrast
        # Higher clipLimit (3.5 instead of 2.0) for more aggressive enhancement
        clahe = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(6, 6))
        l_enhanced = clahe.apply(l)
        
        # ─────────────────────────────────────────────────────────────────────
        # STAGE 2: Morphological crack edge enhancement
        # ─────────────────────────────────────────────────────────────────────
        # Cracks are thin, dark lines. Use morphology to enhance them.
        
        # Top-hat filter: extracts small, thin dark features
        # Kernel size (3x3) targets hair-line cracks (2-5 pixels)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        l_tophat = cv2.morphologyEx(l_enhanced, cv2.MORPH_TOPHAT, kernel)
        
        # Blend morphological enhancement with enhanced brightness
        # Alpha controls how much morphology to add
        # 0.35 provides good balance (visible cracks without over-enhancement)
        alpha = 0.35
        l_final = cv2.addWeighted(l_enhanced, 1.0, l_tophat, alpha, 0)
        
        # ─────────────────────────────────────────────────────────────────────
        # STAGE 3: Contrast stretching for fine features
        # ─────────────────────────────────────────────────────────────────────
        
        # Normalize to full 0-255 range to maximize contrast
        l_final = cv2.normalize(l_final, None, 0, 255, cv2.NORM_MINMAX)
        
        # Merge back to LAB
        lab_enhanced = cv2.merge((l_final, a, b))
        
        # Convert back to BGR
        image_enhanced = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)
        
        return image_enhanced
    
    @staticmethod
    def enhance_standard(image: np.ndarray) -> np.ndarray:
        """Standard (non-crack-specific) CLAHE. Keep for backward compatibility."""
        if image is None:
            return image
        
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)
        
        lab = cv2.merge((l, a, b))
        image = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        return image


# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.3: CLASS-ADAPTIVE SAHI CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

class AdaptiveSAHI:
    """
    Class-adaptive SAHI: different tile sizes/overlaps for different defect types.
    """
    
    # Configuration: {tile_size: pixels, overlap: fraction (0.0-1.0)}
    # Rationale:
    # - Cracks: SMALLER tiles (512) + HIGHER overlap (65%)
    #   ├─ Cracks are thin, can be missed between tiles
    #   └─ Higher overlap ensures complete coverage
    # 
    # - Potholes: MEDIUM tiles (640) + MEDIUM overlap (50%)
    #   ├─ Potholes are larger, more robust to slicing
    #   └─ Standard SAHI settings work well
    # 
    # - Manholes: LARGER tiles (640) + LOWER overlap (40%)
    #   ├─ Manholes are large, easy to detect
    #   └─ Lower overlap saves compute
    
    CONFIG = {
        "crack": {
            "tile_size": 512,
            "overlap": 0.65,
            "reason": "Thin objects need higher resolution and overlap"
        },
        "pothole": {
            "tile_size": 640,
            "overlap": 0.50,
            "reason": "Standard SAHI works well for circular objects"
        },
        "manhole": {
            "tile_size": 640,
            "overlap": 0.40,
            "reason": "Large, easy to detect objects need less overlap"
        },
        "default": {
            "tile_size": 640,
            "overlap": 0.50,
            "reason": "Fallback for unknown classes"
        }
    }
    
    @staticmethod
    def get_config(class_name: str) -> Dict[str, int]:
        """Get SAHI configuration for a class."""
        class_name = class_name.lower()
        return AdaptiveSAHI.CONFIG.get(class_name, AdaptiveSAHI.CONFIG["default"])
    
    @staticmethod
    def get_slices(
        h: int,
        w: int,
        class_name: str = "default"
    ) -> List[tuple]:
        """
        Generate tile coordinates for adaptive SAHI.
        
        Args:
            h, w: Image height, width
            class_name: Defect class (used to select tile size/overlap)
        
        Returns:
            List of (x1, y1, x2, y2) tile coordinates
        """
        config = AdaptiveSAHI.get_config(class_name)
        tile_size = config["tile_size"]
        overlap = config["overlap"]
        
        stride = int(tile_size * (1 - overlap))
        slices = []
        
        for y in range(0, h - tile_size + stride, stride):
            for x in range(0, w - tile_size + stride, stride):
                # Ensure we don't exceed image bounds
                y1 = min(y, h - tile_size)
                x1 = min(x, w - tile_size)
                y2 = y1 + tile_size
                x2 = x1 + tile_size
                slices.append((x1, y1, x2, y2))
        
        # Add edge tiles if needed (handle boundaries)
        # Right edge
        if w - tile_size > 0:
            for y in range(0, h - tile_size + stride, stride):
                y1 = min(y, h - tile_size)
                slices.append((w - tile_size, y1, w, y1 + tile_size))
        
        # Bottom edge
        if h - tile_size > 0:
            for x in range(0, w - tile_size + stride, stride):
                x1 = min(x, w - tile_size)
                slices.append((x1, h - tile_size, x1 + tile_size, h))
        
        # Corner
        if w - tile_size > 0 and h - tile_size > 0:
            slices.append((w - tile_size, h - tile_size, w, h))
        
        return list(set(slices))  # Remove duplicates


# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.4: CLASS-AWARE NMS (Non-Maximum Suppression)
# ═══════════════════════════════════════════════════════════════════════════════

class AdaptiveNMS:
    """
    Class-aware NMS: use different IoU thresholds for different defect types.
    """
    
    # IoU threshold for NMS
    IOU_THRESHOLDS = {
        "crack": 0.30,      # Allow more overlap for thin cracks
        "pothole": 0.45,    # Standard
        "manhole": 0.45,    # Standard
        "default": 0.45,
    }
    
    @staticmethod
    def get_iou_threshold(class_name: str) -> float:
        """Get NMS IoU threshold for a class."""
        class_name = class_name.lower()
        return AdaptiveNMS.IOU_THRESHOLDS.get(class_name, AdaptiveNMS.IOU_THRESHOLDS["default"])
    
    @staticmethod
    def iou(box1: Dict, box2: Dict) -> float:
        """Calculate IoU between two boxes."""
        x1_min, y1_min, x1_max, y1_max = box1["coords"]
        x2_min, y2_min, x2_max, y2_max = box2["coords"]
        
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
    
    @staticmethod
    def apply_nms(detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Apply class-aware NMS to detections.
        
        Args:
            detections: List of detection dicts with 'class', 'confidence', 'bbox'
        
        Returns:
            Filtered detections
        """
        if not detections:
            return []
        
        # Sort by confidence (descending)
        sorted_dets = sorted(detections, key=lambda d: d["confidence"], reverse=True)
        
        keep = []
        
        for i, det in enumerate(sorted_dets):
            class_name = det.get("class", "default")
            iou_threshold = AdaptiveNMS.get_iou_threshold(class_name)
            
            # Check against all kept detections
            suppress = False
            for kept_det in keep:
                if kept_det.get("class", "").lower() != class_name.lower():
                    continue  # Only compare within same class
                
                iou = AdaptiveNMS.iou(det["bbox"], kept_det["bbox"])
                if iou > iou_threshold:
                    suppress = True
                    break
            
            if not suppress:
                keep.append(det)
        
        return keep


# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.5: CLASS-AWARE CONFIDENCE THRESHOLDING
# ═══════════════════════════════════════════════════════════════════════════════

class AdaptiveConfidenceThreshold:
    """
    Class-aware confidence thresholding: use different thresholds per class.
    
    Rationale:
    - Cracks are hard to detect → model less confident → lower threshold
    - Manholes are easy to detect → model very confident → higher threshold
    - Potholes are medium difficulty → standard threshold
    """
    
    CONFIDENCE_THRESHOLDS = {
        "crack": 0.40,      # Lower: cracks are hard, accept more false positives
        "pothole": 0.45,    # Medium: potholes are moderately hard
        "manhole": 0.55,    # Higher: manholes are easy, strict threshold
        "default": 0.50,
    }
    
    @staticmethod
    def get_threshold(class_name: str) -> float:
        """Get confidence threshold for a class."""
        class_name = class_name.lower()
        return AdaptiveConfidenceThreshold.CONFIDENCE_THRESHOLDS.get(
            class_name, AdaptiveConfidenceThreshold.CONFIDENCE_THRESHOLDS["default"]
        )
    
    @staticmethod
    def filter_by_class_confidence(
        detections: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Filter detections using class-specific confidence thresholds."""
        filtered = []
        
        for det in detections:
            class_name = det.get("class", "default")
            threshold = AdaptiveConfidenceThreshold.get_threshold(class_name)
            
            if det["confidence"] >= threshold:
                filtered.append(det)
        
        return filtered


# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.6: TEMPORAL SMOOTHING (for video mode)
# ═══════════════════════════════════════════════════════════════════════════════

class TemporalSmoother:
    """
    Smooth detections across frames to reduce jitter.
    Uses detection history from neighboring frames.
    """
    
    def __init__(self, window_size: int = 3):
        self.window_size = window_size
        self.detection_history = []
    
    def update(self, detections: List[Dict], frame_id: int) -> List[Dict]:
        """
        Smooth current frame detections based on history.
        
        Args:
            detections: Detections in current frame
            frame_id: Current frame number
        
        Returns:
            Smoothed detections
        """
        self.detection_history.append({
            'frame_id': frame_id,
            'detections': detections
        })
        
        # Keep only recent history
        if len(self.detection_history) > self.window_size:
            self.detection_history.pop(0)
        
        # Find detections consistent across frames
        smoothed = []
        
        for det in detections:
            # Look for similar detection in neighboring frames
            similar_count = 1  # Count current frame
            total_confidence = det['confidence']
            
            for hist_entry in self.detection_history[:-1]:  # Exclude current
                # Check if similar detection exists
                for hist_det in hist_entry['detections']:
                    if self._is_similar(det, hist_det):
                        similar_count += 1
                        total_confidence += hist_det['confidence']
                        break
            
            # Boost confidence if seen in multiple frames
            if similar_count > 1:
                det['confidence'] = min(1.0, total_confidence / similar_count * 1.1)
                det['temporal_consistency'] = similar_count
            
            smoothed.append(det)
        
        return smoothed
    
    @staticmethod
    def _is_similar(det1: Dict, det2: Dict, iou_threshold: float = 0.5) -> bool:
        """Check if two detections are similar (same object in different frames)."""
        if det1.get('class') != det2.get('class'):
            return False
        
        # Use IoU to check overlap
        iou = AdaptiveNMS.iou(det1['bbox'], det2['bbox'])
        return iou > iou_threshold


# ═══════════════════════════════════════════════════════════════════════════════
# FIX 1.7: POST-DETECTION REFINEMENT
# ═══════════════════════════════════════════════════════════════════════════════

class RefinementEngine:
    """Refine detection boxes based on image content."""
    
    @staticmethod
    def refine_crack_boxes(
        detections: List[Dict],
        image: np.ndarray
    ) -> List[Dict]:
        """
        For cracks, refine bounding box to match actual crack edges.
        Uses edge detection to tighten boxes.
        """
        refined = []
        
        for det in detections:
            if det['class'].lower() == 'crack':
                x1, y1, x2, y2 = det['bbox']['coords']
                
                # Ensure valid coordinates
                x1, y1 = max(0, x1), max(0, y1)
                x2, y2 = min(image.shape[1], x2), min(image.shape[0], y2)
                
                if x2 <= x1 or y2 <= y1:
                    refined.append(det)
                    continue
                
                # Extract ROI
                roi = image[y1:y2, x1:x2]
                
                # Convert to grayscale
                if len(roi.shape) == 3:
                    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                else:
                    gray = roi
                
                # Edge detection
                edges = cv2.Canny(gray, 50, 150)
                
                # Find contours
                contours, _ = cv2.findContours(
                    edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
                )
                
                if contours:
                    # Get bounding rect of all edges
                    all_points = np.concatenate(contours)
                    rect = cv2.boundingRect(all_points)
                    
                    if rect[2] > 0 and rect[3] > 0:  # Valid rect
                        # Map back to original coordinates
                        refined_x1 = x1 + rect[0]
                        refined_y1 = y1 + rect[1]
                        refined_x2 = refined_x1 + rect[2]
                        refined_y2 = refined_y1 + rect[3]
                        
                        # Update detection
                        det['bbox']['coords'] = (refined_x1, refined_y1, refined_x2, refined_y2)
                        det['bbox']['width'] = refined_x2 - refined_x1
                        det['bbox']['height'] = refined_y2 - refined_y1
                        det['bbox']['area'] = det['bbox']['width'] * det['bbox']['height']
                        
                        # Boost confidence if edge clarity is high
                        edge_density = np.sum(edges) / (edges.shape[0] * edges.shape[1])
                        if edge_density > 0.1:
                            det['confidence'] = min(1.0, det['confidence'] * 1.05)
            
            refined.append(det)
        
        return refined


# ═══════════════════════════════════════════════════════════════════════════════
# INTEGRATION HELPER
# ═══════════════════════════════════════════════════════════════════════════════

def apply_all_phase1_optimizations(
    detections: List[Dict],
    image: np.ndarray,
    enable_temporal_smoothing: bool = False,
    temporal_smoother: Optional[TemporalSmoother] = None,
    frame_id: int = 0,
) -> List[Dict]:
    """
    Apply all Phase 1 optimizations in sequence.
    
    Order matters:
    1. Confidence filtering (remove low-confidence detections)
    2. Geometric filtering (apply physics rules)
    3. NMS (suppress overlapping)
    4. Refinement (tighten boxes)
    5. Temporal smoothing (optional, for video)
    
    Args:
        detections: List of detection dicts
        image: Input image
        enable_temporal_smoothing: Enable temporal smoothing
        temporal_smoother: TemporalSmoother instance
        frame_id: Current frame ID (for temporal smoothing)
    
    Returns:
        Optimized detections list
    """
    
    # Step 1: Class-aware confidence thresholding
    log.info(f"Phase1: Input {len(detections)} detections")
    detections = AdaptiveConfidenceThreshold.filter_by_class_confidence(detections)
    log.info(f"Phase1: After confidence filtering: {len(detections)}")
    
    # Step 2: Geometric filtering
    detections = [d for d in detections if GeometricFilter.is_valid_detection(d)]
    log.info(f"Phase1: After geometric filtering: {len(detections)}")
    
    # Step 3: Class-aware NMS
    detections = AdaptiveNMS.apply_nms(detections)
    log.info(f"Phase1: After NMS: {len(detections)}")
    
    # Step 4: Refinement
    detections = RefinementEngine.refine_crack_boxes(detections, image)
    log.info(f"Phase1: After refinement: {len(detections)}")
    
    # Step 5: Temporal smoothing (optional)
    if enable_temporal_smoothing and temporal_smoother is not None:
        detections = temporal_smoother.update(detections, frame_id)
        log.info(f"Phase1: After temporal smoothing: {len(detections)}")
    
    return detections
