"""
GPS Geotagging for detections — v2 with altitude passthrough
"""
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from math import radians, sin, cos, sqrt, atan2
import sys
from pathlib import Path

# Fix import path
_src_dir = Path(__file__).parent.parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from src.config import DEFAULT_LATITUDE, DEFAULT_LONGITUDE

log = logging.getLogger(__name__)


class GeoTagger:
    """Attach GPS coordinates, altitude, and timestamps to detections."""

    def __init__(self, default_lat: float = DEFAULT_LATITUDE, default_lon: float = DEFAULT_LONGITUDE):
        self.default_lat = default_lat
        self.default_lon = default_lon

    def add_gps(self, detection: Dict[str, Any],
                latitude: Optional[float] = None, longitude: Optional[float] = None,
                altitude: Optional[float] = None) -> Dict[str, Any]:
        result = detection.copy()
        result["gps"] = {
            "latitude": latitude if latitude is not None else self.default_lat,
            "longitude": longitude if longitude is not None else self.default_lon,
            "altitude": altitude,
        }
        result["timestamp"] = datetime.now().isoformat()
        return result

    def add_gps_batch(self, detections: List[Dict[str, Any]],
                      latitude=None, longitude=None, altitude=None) -> List[Dict[str, Any]]:
        return [self.add_gps(d, latitude, longitude, altitude) for d in detections]

    def simulate_trajectory(self, detections, start_lat=None, start_lon=None,
                            step_size: float = 0.0001) -> List[Dict[str, Any]]:
        lat = start_lat if start_lat is not None else self.default_lat
        lon = start_lon if start_lon is not None else self.default_lon
        results = []
        for det in detections:
            results.append(self.add_gps(det, lat, lon))
            lat += step_size
            lon += step_size * 0.5
        return results

    @staticmethod
    def calculate_distance(lat1, lon1, lat2, lon2) -> float:
        R = 6371000
        la1, la2 = radians(lat1), radians(lat2)
        dla, dlo = radians(lat2 - lat1), radians(lon2 - lon1)
        a = sin(dla / 2) ** 2 + cos(la1) * cos(la2) * sin(dlo / 2) ** 2
        return R * 2 * atan2(sqrt(a), sqrt(1 - a))

    def get_location_summary(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not detections:
            return {"count": 0, "bounds": None, "center": None}
        lats = [d["gps"]["latitude"] for d in detections if "gps" in d]
        lons = [d["gps"]["longitude"] for d in detections if "gps" in d]
        if not lats:
            return {"count": 0, "bounds": None, "center": None}
        return {
            "count": len(detections),
            "bounds": {"min_lat": min(lats), "max_lat": max(lats),
                       "min_lon": min(lons), "max_lon": max(lons)},
            "center": {"latitude": sum(lats) / len(lats), "longitude": sum(lons) / len(lons)},
        }
