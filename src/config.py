"""
Configuration module for the Road Irregularity Detection System
YOLOv8n — 3 classes: pothole, crack, manhole
"""
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
ROOT_DIR = Path(__file__).parent.parent

# ── Logging ──
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# ── Paths ──
# ── Paths ──
MODEL_PATH = os.getenv("MODEL_PATH", str(ROOT_DIR / "models" / "road_defect_yolov8.pt"))
YOLO_MODELS = {
    "speed": os.getenv("YOLO_V8_PATH", str(ROOT_DIR / "models" / "road_defect_yolov8.pt")),
    "accuracy": os.getenv("YOLO_V5_PATH", str(ROOT_DIR / "models" / "road_defect_yolov5.pt"))
}
DEFAULT_MODEL_MODE = os.getenv("DEFAULT_MODEL_MODE", "speed")
DATA_DIR = ROOT_DIR / "data"
RESULTS_DIR = ROOT_DIR / "results"
UPLOADS_DIR = DATA_DIR / "uploads"
ANNOTATED_DIR = DATA_DIR / "annotated"
STORAGE_DIR = ROOT_DIR / "storage"

# Create directories
for d in [DATA_DIR, RESULTS_DIR, UPLOADS_DIR, ANNOTATED_DIR, STORAGE_DIR,
          ROOT_DIR / "models", ROOT_DIR / "logs"]:
    d.mkdir(parents=True, exist_ok=True)

# ── Model configuration ──
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", 0.25))
IOU_THRESHOLD = float(os.getenv("IOU_THRESHOLD", 0.45))
IMAGE_SIZE = 640
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "true"
UAV_MODE = os.getenv("UAV_MODE", "true").lower() == "true"  # Phase 3 enhancement

# Class names — 3 classes from Kaggle road damage dataset
CLASS_NAMES = {
    0: "pothole",
    1: "crack",
    2: "manhole",
}

# ── Severity thresholds ──
SEVERITY_CONFIG = {
    "area_max_ref": 50000,      # Reference max area in px² for normalisation
    "weights": {
        "area": 0.6,
        "confidence": 0.4,
    },
    "score_thresholds": {        # Score-based classification (S = w1*A_norm + w2*C)
        "high": 0.65,
        "medium": 0.35,
    },
    "class_weights": {           # Class-specific severity
        "pothole": 1.2,          # Potholes are structurally more dangerous
        "crack": 0.8,            # Cracks are less immediately hazardous
        "manhole": 1.0,          # Manholes are a tripping/vehicle hazard
    },
    # Legacy rule-based thresholds (kept for reference)
    "low": {"area_max": 5000, "confidence_max": 0.6},
    "medium": {"area_max": 15000, "confidence_max": 0.8},
    "high": {"area_min": 15000, "confidence_min": 0.8},
}

# ── GPS Configuration ──
DEFAULT_LATITUDE = float(os.getenv("DEFAULT_LATITUDE", 28.6139))
DEFAULT_LONGITUDE = float(os.getenv("DEFAULT_LONGITUDE", 77.2090))

# ── API Configuration ──
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))

# ── Performance ──
MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", 2))

# ── Small Object Detection (SAHI) ──
# Phase 1: Increased overlap for better crack detection (0.15 → 0.50)
SAHI_TILE_SIZE = int(os.getenv("SAHI_TILE_SIZE", 640))
SAHI_OVERLAP = float(os.getenv("SAHI_OVERLAP", 0.50))  # Phase 1: 50% overlap default

# ── Shape-Based Filtering (Phase 2) ──
CRACK_MIN_ASPECT_RATIO = 1.6  # Elongation threshold for cracks (1.6 is safer)
MIN_DETECTION_AREA = 50       # Filter noise under 50 px² (was 300, too strict)

# ── Storage ──
STORAGE_FILE = STORAGE_DIR / "detection_results.json"
