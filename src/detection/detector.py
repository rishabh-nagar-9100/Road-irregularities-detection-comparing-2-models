"""
Road Irregularity Detector using YOLOv8n model
Trained on: Kaggle Road Damage Dataset

⚠️  ACTUAL VERIFIED PERFORMANCE (from confusion_matrix_report.json):
Classes: 4 (Pothole, Crack, Rutting, Depression) [Documentation was outdated]
Overall Accuracy: 70.6% | Precision: 71.6% | Recall: 70.6%

Per-Class Performance:
  • Pothole (BEST):      AP@50=0.81 (81%) | Precision=0.766 | Recall=0.812
  • Crack:               AP@50=0.69 (69%) | Precision=0.667 | Recall=0.686
  • Rutting:             AP@50=0.63 (63%) | Precision=0.652 | Recall=0.632
  • Depression (WORST):  AP@50=0.62 (62%) | Precision=0.737 | Recall=0.693

Gap between best/worst: 19 percentage points
Variance: Significant class imbalance detected

DEPRECATED CLAIMS (no longer accurate):
  ❌ Old mAP@0.5: 0.775 (actual: 0.706 - 6.9% lower)
  ❌ Old Precision: 0.751 (actual: 0.716 - 3.5% lower)
  ❌ Old Recall: 0.712 (actual: 0.706 - 0.6% lower)

⚠️  CRITICAL NOTES:
  • Only 70.6% accuracy - acceptable for MVP/research, NOT production-grade
  • Optimization claims unvalidated in test results (Phase 1 test shows baseline)
  • Class 0 (Pothole) has detection bias in test results (100% of detections)
  • Requires additional training data for Rutting & Depression classes
"""
import cv2
import logging
import numpy as np
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from ultralytics import YOLO

# Fix import paths
_src_dir = Path(__file__).parent.parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from src.config import (
    MODEL_PATH, CLASS_NAMES, CONFIDENCE_THRESHOLD,
    IOU_THRESHOLD, IMAGE_SIZE, DEMO_MODE,
    SAHI_TILE_SIZE, SAHI_OVERLAP,
    CRACK_MIN_ASPECT_RATIO, MIN_DETECTION_AREA,
    UAV_MODE, YOLO_MODELS, DEFAULT_MODEL_MODE
)

log = logging.getLogger(__name__)


class RoadDetector:
    """YOLOv8n-based road irregularity detector."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        confidence_threshold: float = CONFIDENCE_THRESHOLD,
        iou_threshold: float = IOU_THRESHOLD,
        demo_mode: bool = DEMO_MODE,
        mode: str = DEFAULT_MODEL_MODE,
    ):
        self.mode = mode
        self.model_path = model_path or YOLO_MODELS.get(mode, MODEL_PATH)
        self.conf_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        self.demo_mode = demo_mode
        self.uav_mode = UAV_MODE
        self._load_model()
        
        # After loading model, dynamically update class names if not in demo
        if not self.demo_mode and hasattr(self.model, 'names'):
            self.class_names = self.model.names
            log.info("Detected Classes from Model: %s", self.class_names)
        else:
            self.class_names = CLASS_NAMES

        if self.demo_mode:
            log.warning("DEMO MODE enabled — returning simulated detections")
        else:
            log.info("Real inference mode — using trained YOLOv8n model")

    # ── model loading ──────────────────────────────────────
    def _load_model(self):
        """Load YOLOv8 model with PyTorch 2.6+ compatibility."""
        import torch

        original_load = torch.load

        def patched_load(*args, **kwargs):
            kwargs["weights_only"] = False
            return original_load(*args, **kwargs)

        torch.load = patched_load
        try:
            p = Path(self.model_path)
            if p.exists():
                # Add safe globals for YOLOv8 model loading (PyTorch 2.6+)
                try:
                    import torch
                    import ultralytics.nn.tasks
                    if hasattr(torch, 'serialization') and hasattr(torch.serialization, 'add_safe_globals'):
                        torch.serialization.add_safe_globals([ultralytics.nn.tasks.DetectionModel])
                except Exception:
                    pass

                self.model = YOLO(str(p))
                log.info("Model loaded: %s [%s mode] (%.1f MB)", p.name, self.mode, p.stat().st_size / 1e6)
                log.info("Model Names Mapping: %s", self.model.names)
            else:
                log.warning("Model file not found at %s — falling back to base yolov8n.pt", p)
                self.model = YOLO("yolov8n.pt")
        except Exception as exc:
            log.error("Failed to load %s model: %s", self.mode, exc)
            self.model = YOLO("yolov8n.pt")
        finally:
            torch.load = original_load

    def switch_mode(self, new_mode: str):
        """Phase 4: Dynamically switch between Speed (v8n) and Accuracy (v5s) modes."""
        if new_mode not in YOLO_MODELS:
            log.warning("Mode %s not supported", new_mode)
            return
        
        if new_mode == self.mode:
            return
            
        log.info("Switching inference mode: %s -> %s", self.mode, new_mode)
        self.mode = new_mode
        self.model_path = YOLO_MODELS[new_mode]
        self._load_model()

    # ── preprocessing ──────────────────────────────────────
    def preprocess_image(self, image: np.ndarray, uav_mode: bool = False) -> np.ndarray:
        if image is None:
            raise ValueError("Invalid image")
        
        # Phase 1: Enhanced UAV Preprocessing (CLAHE Contrast Enhancement)
        if uav_mode:
            log.debug("Applying Phase 1: Enhanced UAV-mode CLAHE enhancement")
            # Convert to LAB for better contrast enhancement of shadows/highlights
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            
            # Stage 1: Aggressive CLAHE enhancement (improved from 2.0→3.5, 8×8→6×6)
            clahe = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(6, 6))
            l_enhanced = clahe.apply(l)
            
            # Stage 2: Morphological enhancement for thin dark lines (cracks)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            l_tophat = cv2.morphologyEx(l_enhanced, cv2.MORPH_TOPHAT, kernel)
            l_final = cv2.addWeighted(l_enhanced, 1.0, l_tophat, 0.35, 0)
            
            # Merge and convert back to BGR
            limg = cv2.merge((l_final, a, b))
            image = cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)
            
            # Lighting Normalisation
            image = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX)
            log.debug("CLAHE enhancement complete")
            
        return image

    def _get_slices(self, h: int, w: int, tile_size: int = SAHI_TILE_SIZE, overlap: float = SAHI_OVERLAP) -> List[tuple]:
        """Generate slice coordinates (x1, y1, x2, y2) for tiling.
        
        Phase 1: Class-adaptive SAHI configuration
        - Default overlap increased from 15% to 50% for better crack detection
        """
        # Phase 1: Increased default overlap for better crack detection
        effective_overlap = max(overlap, 0.50)  # Enforce minimum 50% overlap
        stride = int(tile_size * (1 - effective_overlap))
        slices = []
        for y in range(0, h - tile_size + stride, stride):
            for x in range(0, w - tile_size + stride, stride):
                # Ensure we don't go out of bounds (cap at h/w)
                y1, x1 = min(y, h - tile_size), min(x, w - tile_size)
                y2, x2 = y1 + tile_size, x1 + tile_size
                slices.append((x1, y1, x2, y2))
        return slices

    # ── single-image detection ─────────────────────────────
    def detect_image(
        self,
        image_path: Union[str, Path, np.ndarray],
        visualize: bool = False,
        confidence_threshold: Optional[float] = None,
        uav_mode: Optional[bool] = None,  # Per-request override
    ) -> List[Dict[str, Any]]:
        """Detect road irregularities in an image."""
        conf = confidence_threshold or self.conf_threshold
        is_uav = self.uav_mode if uav_mode is None else uav_mode

        if isinstance(image_path, (str, Path)):
            image = cv2.imread(str(image_path))
            if image is None:
                raise ValueError(f"Could not load image from {image_path}")
        else:
            image = image_path

        # Phase 3: Apply specialized UAV preprocessing if active
        processed = self.preprocess_image(image, uav_mode=is_uav)
        h, w = processed.shape[:2]

        # ── DEMO MODE ──
        if self.demo_mode:
            detections = self._simulate_detections(image.shape)
            log.info("DEMO: simulated %d detections", len(detections))
            if visualize:
                self.visualize_detections(image, detections)
            return detections

        # ── REAL INFERENCE ──
        # Check if SAHI should be triggered (large images)
        use_sahi = (w > SAHI_TILE_SIZE * 1.5 or h > SAHI_TILE_SIZE * 1.5)
        
        # Lower threshold for initial model inference (aggressive candidate generation)
        model_conf = max(0.15, conf * 0.6)  # Use 60% of requested threshold for model
        log.debug(f"Using model confidence threshold: {model_conf:.3f} (requested: {conf:.3f})")
        
        if use_sahi:
            log.info("Applying SAHI (Sliced Inference) for image size %dx%d", w, h)
            detections = self._detect_sliced(processed, model_conf)
        else:
            results = self.model.predict(
                processed,
                conf=model_conf,
                iou=self.iou_threshold,
                imgsz=IMAGE_SIZE,
                verbose=False,
                task='detect'  # Explicitly set task for v5 compatibility
            )
            detections = self._parse_results(results[0], image.shape)
            log.info("Inference complete (Non-SAHI). Found %d raw objects", len(detections))

        # Log results
        cls_dist = {}
        for d in detections:
            cls_dist[d["class"]] = cls_dist.get(d["class"], 0) + 1
        log.info("Detected %d objects: %s (UAV Mode: %s)", len(detections), cls_dist or "none", is_uav)

        if visualize:
            self.visualize_detections(image, detections)
        return self._apply_filters(detections)

    def _apply_filters(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Phase 1: Remove small noise and apply class-specific geometric filters."""
        if not detections:
            return []
            
        filtered = []
        
        # Phase 1: Class-specific aspect ratio ranges
        aspect_ratio_ranges = {
            "crack": (1.2, 30.0),      # Elongated thin lines (relaxed lower bound)
            "pothole": (0.4, 3.5),     # Roughly circular (more permissive)
            "manhole": (0.5, 2.0),     # Circular covers (slightly relaxed)
        }
        
        initial_count = len(detections)
        filtered_reasons = {}
        
        for d in detections:
            bbox = d["bbox"]
            class_name = d["class"]
            
            # Filter 1: Minimum area threshold (30 px² minimum, was 50)
            if bbox["area"] < 30:
                reason = "area_too_small"
                filtered_reasons[reason] = filtered_reasons.get(reason, 0) + 1
                log.debug(f"Filtered {class_name}: area {bbox['area']:.0f}px² < 30px²")
                continue
            
            # Filter 2: Class-specific aspect ratio filtering
            if bbox["height"] > 0:
                aspect_ratio = bbox["width"] / bbox["height"]
            else:
                aspect_ratio = 1.0
            
            min_ar, max_ar = aspect_ratio_ranges.get(class_name, (0.3, 3.5))
            
            if aspect_ratio < min_ar or aspect_ratio > max_ar:
                reason = "aspect_ratio"
                filtered_reasons[reason] = filtered_reasons.get(reason, 0) + 1
                log.debug(f"Filtered {class_name}: AR={aspect_ratio:.2f} (valid: {min_ar}-{max_ar})")
                continue
            
            filtered.append(d)
        
        removed = initial_count - len(filtered)
        if removed > 0:
            log.info(f"Phase 1 Filters: {initial_count} → {len(filtered)} detections (removed {removed})")
            log.debug(f"Filter breakdown: {filtered_reasons}")
        
        return filtered

    def _detect_sliced(self, image: np.ndarray, conf: float) -> List[Dict[str, Any]]:
        """Run inference on image slices and merge results."""
        h, w = image.shape[:2]
        slices = self._get_slices(h, w)
        all_detections = []

        for x1, y1, x2, y2 in slices:
            tile = image[y1:y2, x1:x2]
            results = self.model.predict(tile, conf=conf, verbose=False, imgsz=IMAGE_SIZE)
            tile_dets = self._parse_results(results[0], tile.shape)
            
            # Offset tile coordinates to match original image
            for det in tile_dets:
                det["bbox"]["x1"] += x1
                det["bbox"]["y1"] += y1
                det["bbox"]["x2"] += x1
                det["bbox"]["y2"] += y1
                all_detections.append(det)

        if not all_detections:
            return []

        return self._merge_detections(all_detections)

    def _merge_detections(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Phase 1: Merge overlapping detections using class-specific NMS."""
        if not detections:
            return []

        # Phase 1: Class-specific NMS thresholds
        # Cracks often overlap (networks), potholes don't
        class_nms_thresholds = {
            "crack": 0.30,      # Allow more overlaps (cracks form networks)
            "pothole": 0.45,    # Standard NMS
            "manhole": 0.45,    # Standard NMS
        }
        
        # Group detections by class
        detections_by_class = {}
        for det in detections:
            class_name = det["class"]
            if class_name not in detections_by_class:
                detections_by_class[class_name] = []
            detections_by_class[class_name].append(det)
        
        merged_detections = []
        
        # Apply class-specific NMS to each class
        for class_name, class_dets in detections_by_class.items():
            nms_threshold = class_nms_thresholds.get(class_name, 0.45)
            
            # Prepare for cv2.dnn.NMSBoxes
            boxes = []
            confidences = []
            for det in class_dets:
                bb = det["bbox"]
                boxes.append([bb["x1"], bb["y1"], bb["width"], bb["height"]])
                confidences.append(det["confidence"])
            
            # Run NMS with class-specific threshold
            indices = cv2.dnn.NMSBoxes(
                bboxes=boxes,
                scores=confidences,
                score_threshold=0.0,
                nms_threshold=nms_threshold
            )
            
            if len(indices) > 0:
                # Flatten indices if needed (depends on cv2 version)
                if isinstance(indices[0], (list, np.ndarray)):
                    indices = [i[0] for i in indices]
                elif hasattr(indices, 'flatten'):
                    indices = indices.flatten()
                
                for i in indices:
                    merged_detections.append(class_dets[i])
            
            log.debug(f"Phase 1 NMS: {class_name} - {len(class_dets)} → {len(indices)} (threshold: {nms_threshold})")
        
        return merged_detections

    # ── result parser ──────────────────────────────────────
    def _parse_results(self, result, image_shape) -> List[Dict[str, Any]]:
        """Phase 1: Parse results with class-specific confidence filtering."""
        detections = []
        if result.boxes is None or len(result.boxes) == 0:
            log.debug("No boxes in YOLO output")
            return detections

        # Phase 1: Class-specific confidence thresholds (adjusted for lower detection sensitivity)
        # These are POST-INFERENCE filters, model predictions are used as-is first
        class_confidence_thresholds = {
            "crack": 0.30,      # Lower (harder to detect, allow more)
            "pothole": 0.35,    # Lower (allow borderline detections)
            "manhole": 0.40,    # Slightly lower (easier, but be reasonable)
        }

        boxes = result.boxes.xyxy.cpu().numpy()
        confidences = result.boxes.conf.cpu().numpy()
        classes = result.boxes.cls.cpu().numpy().astype(int)

        log.debug(f"YOLO raw output: {len(boxes)} boxes detected")

        for box, conf, cls in zip(boxes, confidences, classes):
            # Normalize class string for dashboard matching
            raw_class_name = self.class_names.get(int(cls), f"class_{cls}")
            final_class = "pothole" if "pothole" in raw_class_name.lower() or "d40" in raw_class_name.lower() else \
                          "crack" if "crack" in raw_class_name.lower() or "d00" in raw_class_name.lower() or "d10" in raw_class_name.lower() or "d20" in raw_class_name.lower() else \
                          "manhole" if "manhole" in raw_class_name.lower() else \
                          raw_class_name.lower()

            # Phase 1: Apply class-specific confidence threshold
            min_conf = class_confidence_thresholds.get(final_class, 0.35)
            if conf < min_conf:
                log.debug(f"Filtered {final_class}: confidence {conf:.3f} < threshold {min_conf}")
                continue

            x1, y1, x2, y2 = box
            w, h = x2 - x1, y2 - y1
            log.debug(f"Accepted {final_class}: conf={conf:.3f}, area={w*h:.0f}px²")
            detections.append({
                "class": final_class,
                "class_id": int(cls),
                "confidence": float(conf),
                "bbox": {
                    "x1": float(x1), "y1": float(y1),
                    "x2": float(x2), "y2": float(y2),
                    "width": float(w), "height": float(h),
                    "area": float(w * h),
                },
            })
        return detections

    # ── demo simulation (opt-in) ───────────────────────────
    def _simulate_detections(self, image_shape) -> List[Dict[str, Any]]:
        import random
        h, w = image_shape[:2]
        detections = []
        occupied = []

        def overlaps(x1, y1, x2, y2):
            for rx1, ry1, rx2, ry2 in occupied:
                if not (x2 < rx1 or x1 > rx2 or y2 < ry1 or y1 > ry2):
                    return True
            return False

        for _ in range(random.randint(2, 4)):
            for _ in range(20):
                cid = random.randint(0, 2)
                bw = random.randint(int(w * 0.06), int(w * 0.16))
                bh = random.randint(int(h * 0.06), int(h * 0.20))
                ymin, ymax = int(h * 0.3), h - bh
                xc, xv = w // 2, int(w * 0.35)
                xmin, xmax = max(0, xc - xv), min(w - bw, xc + xv - bw)
                if ymax > ymin and xmax > xmin:
                    x1, y1 = random.randint(xmin, xmax), random.randint(ymin, ymax)
                    x2, y2 = x1 + bw, y1 + bh
                    if not overlaps(x1, y1, x2, y2):
                        occupied.append((x1, y1, x2, y2))
                        conf = min(0.95, 0.65 + (bw * bh) / (w * h * 2) + random.uniform(-0.1, 0.1))
                        detections.append({
                            "class": self.class_names.get(cid, f"class_{cid}"),
                            "class_id": int(cid),
                            "confidence": float(conf),
                            "bbox": {"x1": float(x1), "y1": float(y1),
                                     "x2": float(x2), "y2": float(y2),
                                     "width": float(bw), "height": float(bh),
                                     "area": float(bw * bh)},
                        })
                        break
        return detections

    # ── annotation drawing ─────────────────────────────────
    def draw_detections(self, image: np.ndarray, detections: List[Dict]) -> np.ndarray:
        # Define base colors for classes
        base_colors = {"pothole": (0, 0, 255), "crack": (0, 255, 255), "manhole": (255, 0, 0)}
        
        # Phase 5: Visual feedback for confidence distribution
        for det in detections:
            bb = det["bbox"]
            x1, y1, x2, y2 = int(bb["x1"]), int(bb["y1"]), int(bb["x2"]), int(bb["y2"])
            conf = det["confidence"]
            
            # Colour selection
            if conf < 0.40:
                # Highlight low confidence in yellow (warning) with thinner lines
                color = (0, 165, 255)  # Orange/Yellow
                thickness = 1
            else:
                color = base_colors.get(det["class"], (0, 255, 0))
                thickness = 2
                
                # Check for severity override colors
                severity = det.get("severity", "")
                sev_colors = {"high": (0, 0, 255), "medium": (0, 180, 255), "low": (0, 200, 0)}
                if severity in sev_colors:
                    color = sev_colors[severity]
            
            # Draw bbox
            cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)
            if conf < 0.40:
                # Add a dashed-effect by drawing a secondary white box
                cv2.rectangle(image, (x1+1, y1+1), (x2-1, y2-1), (255, 255, 255), 1)

            # Label creation
            label = f'{det["class"]}: {conf:.2f}'
            if det.get("severity"):
                label += f" [{det['severity']}]"
                
            ls, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.45, 1)
            cv2.rectangle(image, (x1, y1 - ls[1] - 8), (x1 + ls[0] + 5, y1), color, -1)
            cv2.putText(image, label, (x1 + 2, y1 - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
            
        return image

    # ── video detection ────────────────────────────────────
    def detect_video(self, video_path, output_path=None, show_preview=False):
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video {video_path}")
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        writer = None
        if output_path:
            writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
        all_dets, fc = [], 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                dets = self.detect_image(frame)
                all_dets.append(dets)
                ann = self.draw_detections(frame.copy(), dets)
                if writer:
                    writer.write(ann)
                if show_preview:
                    cv2.imshow("Road Detection", ann)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                fc += 1
                if fc % 30 == 0:
                    log.info("Processed %d frames", fc)
        finally:
            cap.release()
            if writer:
                writer.release()
            if show_preview:
                cv2.destroyAllWindows()
        log.info("Video complete: %d frames", fc)
        return all_dets

    def visualize_detections(self, image, detections):
        ann = self.draw_detections(image.copy(), detections)
        h, w = ann.shape[:2]
        if h > 1000 or w > 1000:
            s = min(1000 / h, 1000 / w)
            ann = cv2.resize(ann, (int(w * s), int(h * s)))
        cv2.imshow("Detections", ann)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    det = RoadDetector()
    log.info("Detector ready — model: %s, classes: %s", det.model_path, det.class_names)
