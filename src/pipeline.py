"""
Complete detection pipeline — v2
Integrates detection, severity estimation (with altitude), and geotagging.
"""
import logging
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import cv2
import numpy as np
import sys

# Add src directory to path for proper imports
_src_dir = Path(__file__).parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from src.detection.detector import RoadDetector
from src.severity.estimator import SeverityEstimator
from src.geotagging.geotagger import GeoTagger
from src.config import DEMO_MODE

log = logging.getLogger(__name__)


class DetectionPipeline:
    """End-to-end pipeline for road irregularity detection."""

    def __init__(
        self,
        model_path: Optional[str] = None,
        confidence_threshold: float = 0.5,
        default_lat: float = 28.6139,
        default_lon: float = 77.2090,
        demo_mode: bool = DEMO_MODE,
    ):
        self.detector = RoadDetector(
            model_path=model_path,
            confidence_threshold=confidence_threshold,
            demo_mode=demo_mode,
        )
        self.severity_estimator = SeverityEstimator()
        self.geotagger = GeoTagger(default_lat=default_lat, default_lon=default_lon)
        log.info("Pipeline initialised (demo_mode=%s)", demo_mode)

    def process_image(
        self,
        image_path: Union[str, Path, np.ndarray],
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        altitude: Optional[float] = None,
        visualize: bool = False,
        confidence_threshold: Optional[float] = None,
        uav_mode: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """Process a single image through detect → severity → geotag."""
        detections = self.detector.detect_image(
            image_path, visualize=False,
            confidence_threshold=confidence_threshold,
            uav_mode=uav_mode,
        )
        if not detections:
            return []

        # Severity (with optional altitude normalisation)
        detections = self.severity_estimator.estimate_batch(detections, altitude=altitude)

        # GPS
        detections = self.geotagger.add_gps_batch(
            detections, latitude=latitude, longitude=longitude, altitude=altitude,
        )

        if visualize:
            img = cv2.imread(str(image_path)) if isinstance(image_path, (str, Path)) else image_path
            self.detector.visualize_detections(img, detections)

        return detections

    def process_video(
        self, video_path, output_path=None,
        start_lat=None, start_lon=None, show_preview=False,
    ):
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video {video_path}")
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        writer = cv2.VideoWriter(output_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h)) if output_path else None
        all_results, fc = [], 0
        lat = start_lat or self.geotagger.default_lat
        lon = start_lon or self.geotagger.default_lon
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                res = self.process_image(frame, latitude=lat, longitude=lon)
                all_results.append(res)
                ann = self.detector.draw_detections(frame.copy(), res)
                cv2.putText(ann, f"Frame {fc}/{total} | {len(res)} dets", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                if writer:
                    writer.write(ann)
                if show_preview:
                    cv2.imshow("Road Detection Pipeline", ann)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                lat += 0.0001
                lon += 0.00005
                fc += 1
                if fc % 30 == 0:
                    log.info("Video progress: %d/%d", fc, total)
        finally:
            cap.release()
            if writer:
                writer.release()
            if show_preview:
                cv2.destroyAllWindows()
        log.info("Video complete: %d frames", fc)
        return all_results

    def get_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not results:
            return {"total_detections": 0, "by_class": {}, "severity_stats": {}, "location_summary": {}}
        class_counts = {}
        for d in results:
            class_counts[d["class"]] = class_counts.get(d["class"], 0) + 1
        return {
            "total_detections": len(results),
            "by_class": class_counts,
            "severity_stats": self.severity_estimator.get_severity_statistics(results),
            "location_summary": self.geotagger.get_location_summary(results),
        }
