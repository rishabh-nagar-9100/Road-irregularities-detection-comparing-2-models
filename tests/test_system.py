"""
Unit tests for the Road Irregularity Detection System.

Run with: python -m pytest tests/ -v
"""
import sys
import json
import tempfile
from pathlib import Path

import numpy as np
import pytest

# Add src to path so modules resolve
SRC = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(SRC))


# ──────────────────────────────────────────────────────────
# Config
# ──────────────────────────────────────────────────────────
class TestConfig:
    def test_class_names(self):
        from config import CLASS_NAMES
        assert CLASS_NAMES == {0: "pothole", 1: "crack", 2: "manhole"}

    def test_model_path_points_to_correct_file(self):
        from config import MODEL_PATH
        assert "road_defect_yolov8" in MODEL_PATH

    def test_demo_mode_is_false(self):
        from config import DEMO_MODE
        assert DEMO_MODE is False, "Demo mode should be disabled for production"


# ──────────────────────────────────────────────────────────
# Severity Estimator
# ──────────────────────────────────────────────────────────
class TestSeverityEstimator:
    @pytest.fixture
    def estimator(self):
        from severity.estimator import SeverityEstimator
        return SeverityEstimator()

    def _det(self, area, conf, cls="pothole"):
        return {"class": cls, "confidence": conf, "bbox": {"area": area}}

    def test_high_severity_large_area(self, estimator):
        d = self._det(40000, 0.9)
        assert estimator.estimate_severity(d) == "high"

    def test_low_severity_small_area_low_conf(self, estimator):
        d = self._det(1000, 0.3)
        assert estimator.estimate_severity(d) == "low"

    def test_medium_severity_mid_range(self, estimator):
        d = self._det(12000, 0.55)
        sev = estimator.estimate_severity(d)
        assert sev == "medium"

    def test_score_range(self, estimator):
        d = self._det(10000, 0.7)
        score = estimator.get_severity_score(d)
        assert 0 <= score <= 1

    def test_altitude_reduces_severity(self, estimator):
        d = self._det(20000, 0.7)
        score_ground = estimator.get_severity_score(d, altitude=10)
        score_high = estimator.get_severity_score(d, altitude=30)
        assert score_high < score_ground, "Higher altitude should reduce severity score"

    def test_class_weights(self, estimator):
        pot = self._det(10000, 0.6, cls="pothole")
        crack = self._det(10000, 0.6, cls="crack")
        assert estimator.get_severity_score(pot) > estimator.get_severity_score(crack)

    def test_batch_adds_fields(self, estimator):
        dets = [self._det(5000, 0.5), self._det(20000, 0.9)]
        result = estimator.estimate_batch(dets)
        for d in result:
            assert "severity" in d
            assert "severity_score" in d
            assert d["severity"] in ("low", "medium", "high")

    def test_statistics(self, estimator):
        dets = [self._det(1000, 0.3), self._det(30000, 0.9)]
        stats = estimator.get_severity_statistics(dets)
        assert stats["total"] == 2
        assert stats["low"] + stats["medium"] + stats["high"] == 2


# ──────────────────────────────────────────────────────────
# GeoTagger
# ──────────────────────────────────────────────────────────
class TestGeoTagger:
    @pytest.fixture
    def tagger(self):
        from geotagging.geotagger import GeoTagger
        return GeoTagger(default_lat=28.0, default_lon=77.0)

    def test_add_gps_defaults(self, tagger):
        d = {"class": "pothole"}
        r = tagger.add_gps(d)
        assert r["gps"]["latitude"] == 28.0
        assert r["gps"]["longitude"] == 77.0
        assert "timestamp" in r

    def test_add_gps_custom(self, tagger):
        d = {"class": "crack"}
        r = tagger.add_gps(d, latitude=40.0, longitude=-74.0, altitude=15.0)
        assert r["gps"]["latitude"] == 40.0
        assert r["gps"]["altitude"] == 15.0

    def test_batch(self, tagger):
        dets = [{"class": "pothole"}, {"class": "crack"}]
        result = tagger.add_gps_batch(dets, latitude=10.0, longitude=20.0)
        assert len(result) == 2
        assert all("gps" in d for d in result)

    def test_haversine_distance(self, tagger):
        dist = tagger.calculate_distance(28.6139, 77.2090, 28.6239, 77.2190)
        assert 1000 < dist < 2000  # roughly 1-2 km

    def test_location_summary(self, tagger):
        dets = tagger.add_gps_batch([{"class": "a"}, {"class": "b"}], 28.0, 77.0)
        summary = tagger.get_location_summary(dets)
        assert summary["count"] == 2
        assert summary["center"]["latitude"] == 28.0


# ──────────────────────────────────────────────────────────
# Storage
# ──────────────────────────────────────────────────────────
class TestStorage:
    @pytest.fixture
    def store(self, tmp_path):
        from storage.db import ResultStore
        return ResultStore(path=tmp_path / "test_results.json")

    def test_save_and_retrieve(self, store):
        rid = store.save({"filename": "test.jpg", "detections": [{"class": "pothole"}]})
        assert isinstance(rid, str)
        entry = store.get_by_id(rid)
        assert entry is not None
        assert entry["filename"] == "test.jpg"

    def test_count(self, store):
        assert store.count() == 0
        store.save({"detections": []})
        assert store.count() == 1

    def test_clear(self, store):
        store.save({"detections": []})
        store.save({"detections": []})
        n = store.clear()
        assert n == 2
        assert store.count() == 0

    def test_query_filter(self, store):
        store.save({"detections": [
            {"class": "pothole", "severity": "high", "confidence": 0.9, "bbox": {"area": 1000}},
            {"class": "crack", "severity": "low", "confidence": 0.4, "bbox": {"area": 500}},
        ]})
        highs = store.query(severity="high")
        assert len(highs) == 1
        assert highs[0]["class"] == "pothole"

    def test_persistence(self, tmp_path):
        from storage.db import ResultStore
        path = tmp_path / "persist.json"
        s1 = ResultStore(path=path)
        s1.save({"detections": [{"class": "crack"}]})
        # New instance reads from same file
        s2 = ResultStore(path=path)
        assert s2.count() == 1


# ──────────────────────────────────────────────────────────
# Detector (demo mode only — avoids needing GPU)
# ──────────────────────────────────────────────────────────
class TestDetectorDemo:
    @pytest.fixture
    def detector(self):
        from detection.detector import RoadDetector
        return RoadDetector(demo_mode=True)

    def test_simulate_detections(self, detector):
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        dets = detector.detect_image(img)
        assert isinstance(dets, list)
        assert len(dets) >= 2
        for d in dets:
            assert "class" in d
            assert "confidence" in d
            assert "bbox" in d
            assert d["class"] in ("pothole", "crack", "manhole")

    def test_draw_detections(self, detector):
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        dets = detector.detect_image(img)
        annotated = detector.draw_detections(img.copy(), dets)
        assert annotated.shape == img.shape
