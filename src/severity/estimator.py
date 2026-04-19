"""
Severity estimation for road irregularities.

Upgrade v2:
- Score-based classification using composite S = w1·A_norm + w2·C
- Class-specific severity multipliers
- Altitude-aware area normalisation (when telemetry available)
"""
import logging
from typing import Dict, Any, List, Optional
import sys
from pathlib import Path

# Fix import path
_src_dir = Path(__file__).parent.parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from src.config import SEVERITY_CONFIG

log = logging.getLogger(__name__)


class SeverityEstimator:
    """Estimate road-defect severity from bbox area, confidence, class, and altitude."""

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or SEVERITY_CONFIG
        self.area_max_ref = self.config.get("area_max_ref", 50000)
        self.weights = self.config.get("weights", {"area": 0.6, "confidence": 0.4})
        self.score_thresholds = self.config.get("score_thresholds", {"high": 0.65, "medium": 0.35})
        self.class_weights = self.config.get("class_weights", {"pothole": 1.2, "crack": 0.8, "manhole": 1.0})

    # ── single detection ───────────────────────────────────
    def estimate_severity(
        self,
        detection: Dict[str, Any],
        altitude: Optional[float] = None,
    ) -> str:
        """
        Classify severity using composite score S.

        If altitude is provided, pixel area is normalised to approximate
        physical area: real_area_factor = (altitude / ref_altitude)^2
        """
        score = self.get_severity_score(detection, altitude)
        if score >= self.score_thresholds["high"]:
            return "high"
        elif score >= self.score_thresholds["medium"]:
            return "medium"
        return "low"

    # ── composite score ────────────────────────────────────
    def get_severity_score(
        self,
        detection: Dict[str, Any],
        altitude: Optional[float] = None,
    ) -> float:
        """
        Compute S = w_area · A_norm · class_weight + w_conf · C

        When altitude is supplied, A_norm is scaled by (ref_alt / altitude)²
        so that defects photographed from higher altitudes are not penalised.
        ref_alt is fixed at 10 m (typical low-altitude UAV survey).
        """
        area = detection["bbox"]["area"]
        confidence = detection["confidence"]
        class_name = detection.get("class", "")

        # Normalise area
        norm_area = min(area / self.area_max_ref, 1.0)

        # Altitude correction (optional)
        if altitude is not None and altitude > 0:
            ref_alt = 10.0  # reference altitude in metres
            altitude_factor = (ref_alt / altitude) ** 2
            norm_area = min(norm_area * altitude_factor, 1.0)

        # Class-specific weight
        cw = self.class_weights.get(class_name, 1.0)

        score = (
            self.weights["area"] * norm_area * cw
            + self.weights["confidence"] * confidence
        )
        return round(min(score, 1.0), 4)

    # ── batch ──────────────────────────────────────────────
    def estimate_batch(
        self,
        detections: List[Dict[str, Any]],
        altitude: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        results = []
        for det in detections:
            d = det.copy()
            d["severity"] = self.estimate_severity(det, altitude)
            d["severity_score"] = self.get_severity_score(det, altitude)
            results.append(d)
        return results

    # ── statistics ─────────────────────────────────────────
    def get_severity_statistics(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not detections:
            return {"total": 0, "low": 0, "medium": 0, "high": 0,
                    "percentages": {"low": 0, "medium": 0, "high": 0}}
        enriched = self.estimate_batch(detections)
        total = len(enriched)
        counts = {"low": 0, "medium": 0, "high": 0}
        for d in enriched:
            counts[d["severity"]] = counts.get(d["severity"], 0) + 1
        return {
            "total": total, **counts,
            "percentages": {k: round(v / total * 100, 1) for k, v in counts.items()},
        }


if __name__ == "__main__":
    est = SeverityEstimator()
    td = {"class": "pothole", "confidence": 0.91, "bbox": {"area": 18000}}
    sev = est.estimate_severity(td)
    score = est.get_severity_score(td)
    sev_alt = est.estimate_severity(td, altitude=20.0)
    score_alt = est.get_severity_score(td, altitude=20.0)
    print(f"No altitude — severity: {sev}, score: {score:.3f}")
    print(f"At 20m alt  — severity: {sev_alt}, score: {score_alt:.3f}")
