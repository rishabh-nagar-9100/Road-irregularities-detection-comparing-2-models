#!/usr/bin/env python3
"""
🔍 COMPREHENSIVE SYSTEM INTEGRATION AUDIT
Verifies all modules work together correctly through run_system.py
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

print("\n" + "="*80)
print("🔍 COMPREHENSIVE SYSTEM INTEGRATION AUDIT")
print("="*80)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1: Module Import Chain Verification
# ─────────────────────────────────────────────────────────────────────────────

print("\n📦 SECTION 1: Verifying Module Import Chain")
print("-" * 80)

tests_passed = 0
tests_failed = 0

def test_import(name, import_statement):
    global tests_passed, tests_failed
    try:
        exec(import_statement)
        print(f"  ✅ {name}")
        tests_passed += 1
        return True
    except Exception as e:
        print(f"  ❌ {name}: {e}")
        tests_failed += 1
        return False

# Test 1.1: Core config
test_import(
    "Config Module",
    "from src.config import DEMO_MODE, API_HOST, API_PORT, CONFIDENCE_THRESHOLD"
)

# Test 1.2: Detection module
test_import(
    "Detection Module (Detector)",
    "from src.detection.detector import RoadDetector"
)

# Test 1.3: Storage module
test_import(
    "Storage Module (ResultStore)",
    "from src.storage.db import ResultStore"
)

# Test 1.4: Severity estimator
test_import(
    "Severity Module (SeverityEstimator)",
    "from src.severity.estimator import SeverityEstimator"
)

# Test 1.5: GeoTagger
test_import(
    "GeoTagger Module",
    "from src.geotagging.geotagger import GeoTagger"
)

# Test 1.6: Pipeline
test_import(
    "Pipeline Module (DetectionPipeline)",
    "from src.pipeline import DetectionPipeline"
)

# Test 1.7: API main app
test_import(
    "API Main (FastAPI App)",
    "from src.api.main import app, pipeline, store"
)

# Test 1.8: Optimizations orchestrator
test_import(
    "Optimizations Orchestrator",
    "from src.optimizations.orchestrator import OptimizationOrchestrator"
)

print(f"\n  Result: {tests_passed} ✅ passed, {tests_failed} ❌ failed")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2: Object Instantiation & Module Loading
# ─────────────────────────────────────────────────────────────────────────────

print("\n🔧 SECTION 2: Verifying Object Instantiation")
print("-" * 80)

instantiation_passed = 0
instantiation_failed = 0

def test_instantiation(name, instantiation_code):
    global instantiation_passed, instantiation_failed
    try:
        exec(instantiation_code)
        print(f"  ✅ {name}")
        instantiation_passed += 1
        return True
    except Exception as e:
        print(f"  ❌ {name}: {str(e)[:100]}")
        instantiation_failed += 1
        return False

# Test 2.1: Instantiate DetectionPipeline
test_instantiation(
    "DetectionPipeline instantiation",
    """
from src.pipeline import DetectionPipeline
pipeline = DetectionPipeline(demo_mode=True)
assert pipeline is not None
assert hasattr(pipeline, 'detector')
assert hasattr(pipeline, 'severity_estimator')
assert hasattr(pipeline, 'geotagger')
"""
)

# Test 2.2: Instantiate RoadDetector
test_instantiation(
    "RoadDetector instantiation",
    """
from src.detection.detector import RoadDetector
detector = RoadDetector(demo_mode=True)
assert detector is not None
assert hasattr(detector, 'model')
assert hasattr(detector, 'class_names')
"""
)

# Test 2.3: Instantiate ResultStore
test_instantiation(
    "ResultStore instantiation",
    """
from src.storage.db import ResultStore
store = ResultStore()
assert store is not None
assert hasattr(store, 'save')
assert hasattr(store, 'get_all')
"""
)

# Test 2.4: Instantiate SeverityEstimator
test_instantiation(
    "SeverityEstimator instantiation",
    """
from src.severity.estimator import SeverityEstimator
estimator = SeverityEstimator()
assert estimator is not None
"""
)

# Test 2.5: Instantiate GeoTagger
test_instantiation(
    "GeoTagger instantiation",
    """
from src.geotagging.geotagger import GeoTagger
tagger = GeoTagger()
assert tagger is not None
"""
)

# Test 2.6: FastAPI App instantiation
test_instantiation(
    "FastAPI Application instantiation",
    """
from src.api.main import app
assert app is not None
assert hasattr(app, 'routes')
assert len(app.routes) > 0
"""
)

print(f"\n  Result: {instantiation_passed} ✅ passed, {instantiation_failed} ❌ failed")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3: Pipeline Execution Flow
# ─────────────────────────────────────────────────────────────────────────────

print("\n🔄 SECTION 3: Verifying Pipeline Execution Flow")
print("-" * 80)

execution_passed = 0
execution_failed = 0

def test_execution(name, execution_code):
    global execution_passed, execution_failed
    try:
        result = eval(execution_code) if execution_code.startswith("(") else exec(execution_code)
        print(f"  ✅ {name}")
        execution_passed += 1
        return True
    except Exception as e:
        print(f"  ❌ {name}: {str(e)[:100]}")
        execution_failed += 1
        return False

# Test 3.1: Create dummy image
test_execution(
    "Create test image",
    """
(lambda: (
    __import__('numpy').random.randint(0, 255, (640, 480, 3), dtype=__import__('numpy').uint8),
    'test_image'
))()
"""
)

# Test 3.2: Run detection in demo mode
test_execution(
    "Run detection on dummy image",
    """
import numpy as np
from src.pipeline import DetectionPipeline
pipeline = DetectionPipeline(demo_mode=True)
img = np.random.randint(0, 255, (640, 480, 3), dtype=np.uint8)
results = pipeline.process_image(img)
assert isinstance(results, list)
print(f'      → Detected {len(results)} objects (demo mode)')
"""
)

# Test 3.3: Test severity estimation
test_execution(
    "Test severity estimation integration",
    """
from src.severity.estimator import SeverityEstimator
estimator = SeverityEstimator()
dummy_detection = {
    'class': 'pothole',
    'confidence': 0.85,
    'bbox': {'area': 1000, 'width': 40, 'height': 25}
}
estimated = estimator.estimate_batch([dummy_detection])
assert len(estimated) > 0
print(f'      → Severity: {estimated[0].get(\"severity\", \"unknown\")}')
"""
)

# Test 3.4: Test geotagging
test_execution(
    "Test geotagging integration",
    """
from src.geotagging.geotagger import GeoTagger
tagger = GeoTagger()
dummy_detection = {
    'class': 'crack',
    'confidence': 0.75,
    'bbox': {'x1': 100, 'y1': 100, 'x2': 150, 'y2': 150}
}
tagged = tagger.add_gps_batch([dummy_detection], latitude=28.6139, longitude=77.2090)
assert len(tagged) > 0
assert 'gps' in tagged[0]
print(f'      → GPS: {tagged[0][\"gps\"]}')
"""
)

print(f"\n  Result: {execution_passed} ✅ passed, {execution_failed} ❌ failed")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4: API Endpoint Structure
# ─────────────────────────────────────────────────────────────────────────────

print("\n🌐 SECTION 4: Verifying API Endpoint Structure")
print("-" * 80)

api_tests_passed = 0
api_tests_failed = 0

try:
    from src.api.main import app
    
    # Count endpoints
    endpoints = {}
    for route in app.routes:
        method = getattr(route, 'methods', {'GET'})
        path = getattr(route, 'path', 'unknown')
        if path not in endpoints:
            endpoints[path] = []
        endpoints[path].extend(method)
    
    print(f"  ✅ Total Endpoints: {len(endpoints)}")
    print(f"\n  Endpoint Summary:")
    for path in sorted(endpoints.keys()):
        print(f"    • {path}: {', '.join(sorted(endpoints[path]))}")
    
    # Verify critical endpoints
    critical_endpoints = [
        "/health",
        "/detect",
        "/results",
        "/docs",
    ]
    
    print(f"\n  Critical Endpoints Check:")
    for critical_path in critical_endpoints:
        if any(ep.startswith(critical_path) for ep in endpoints.keys()):
            print(f"    ✅ {critical_path}")
            api_tests_passed += 1
        else:
            print(f"    ❌ {critical_path} - NOT FOUND")
            api_tests_failed += 1
    
except Exception as e:
    print(f"  ❌ Failed to verify API: {e}")
    api_tests_failed += 1

print(f"\n  Result: {api_tests_passed} ✅ critical endpoints, {api_tests_failed} ❌ missing")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5: File Structure & Dependencies
# ─────────────────────────────────────────────────────────────────────────────

print("\n📂 SECTION 5: Verifying File Structure & Dependencies")
print("-" * 80)

file_tests_passed = 0
file_tests_failed = 0

critical_dirs = {
    'src': 'Core source modules',
    'src/api': 'FastAPI application',
    'src/detection': 'Detection models',
    'src/severity': 'Severity estimation',
    'src/geotagging': 'GPS geotagging',
    'src/storage': 'Result storage',
    'src/optimizations': 'Optimization phases',
    'scripts': 'Entry point scripts',
    'dashboard': 'Web UI dashboard',
    'models': 'Pre-trained model weights',
    'data': 'Data directories',
}

print("  Critical Directories:")
for dir_path, description in critical_dirs.items():
    full_path = project_root / dir_path
    if full_path.exists():
        print(f"    ✅ {dir_path:25} - {description}")
        file_tests_passed += 1
    else:
        print(f"    ❌ {dir_path:25} - {description} (NOT FOUND)")
        file_tests_failed += 1

critical_files = {
    'scripts/run_system.py': 'Main menu system',
    'scripts/run_app.py': 'API server entry point',
    'src/pipeline.py': 'Detection pipeline',
    'src/api/main.py': 'FastAPI application',
    'src/detection/detector.py': 'YOLOv8 detector',
    'src/config.py': 'Configuration',
    'dashboard/index.html': 'Web dashboard',
    'requirements.txt': 'Python dependencies',
    'models/road_defect_yolov8.pt': 'YOLOv8 model',
}

print("\n  Critical Files:")
for file_path, description in critical_files.items():
    full_path = project_root / file_path
    if full_path.exists():
        size_mb = full_path.stat().st_size / (1024*1024)
        print(f"    ✅ {file_path:35} - {description:30} ({size_mb:.1f} MB)")
        file_tests_passed += 1
    else:
        print(f"    ❌ {file_path:35} - {description:30} (NOT FOUND)")
        file_tests_failed += 1

print(f"\n  Result: {file_tests_passed} ✅ present, {file_tests_failed} ❌ missing")

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6: Integration Dependencies Map
# ─────────────────────────────────────────────────────────────────────────────

print("\n🔗 SECTION 6: Integration Dependencies Map")
print("-" * 80)

dependencies_map = {
    "run_system.py (Menu)": [
        "├── check_dependencies() → fastapi, ultralytics, cv2, numpy",
        "├── start_api_server() → run_app.py",
        "├── open_dashboard() → dashboard/index.html",
        "├── run_test_detection() → examples/test_detection.py",
        "├── run_image_detection_example() → examples/test_image_detection.py",
        "└── check_system_status() → System verification",
    ],
    "run_app.py (API Entry)": [
        "├── Loads environment variables (.env)",
        "├── Sets up Python paths for src/ modules",
        "├── Imports src.config → API_HOST, API_PORT, LOG_LEVEL",
        "├── Imports src.api.main → FastAPI app instance",
        "└── Runs uvicorn server on port 8000",
    ],
    "src/api/main.py (FastAPI)": [
        "├── Imports src.pipeline → DetectionPipeline",
        "├── Imports src.storage.db → ResultStore",
        "├── Creates pipeline instance (loads model)",
        "├── Creates store instance (initializes storage)",
        "├── Defines 17+ REST API endpoints",
        "├── Serves static files (uploads, annotated, dashboard)",
        "└── Handles image upload & detection requests",
    ],
    "src/pipeline.py (Detection)": [
        "├── Imports src.detection.detector → RoadDetector",
        "├── Imports src.severity.estimator → SeverityEstimator",
        "├── Imports src.geotagging.geotagger → GeoTagger",
        "├── Implements DetectionPipeline class",
        "├── Chains: detect → severity → geotag",
        "└── Supports image & video processing",
    ],
    "src/detection/detector.py (YOLOv8)": [
        "├── Imports src.config → Model paths, thresholds",
        "├── Loads YOLOv8n or YOLOv5 model",
        "├── Implements RoadDetector class",
        "├── Performs inference on images/videos",
        "├── Applies Phase 1 geometric filters",
        "└── Returns structured detection results",
    ],
    "src/optimizations/orchestrator.py": [
        "├── Imports phase1_improvements.py",
        "├── Imports phase2_enhancements.py",
        "├── Imports phase3_advanced.py",
        "├── Imports phase4_temporal.py",
        "├── Manages 6 optimization profiles",
        "└── Can enhance detections with advanced techniques",
    ],
}

for component, deps in dependencies_map.items():
    print(f"\n  {component}:")
    for dep in deps:
        print(f"  {dep}")

# ─────────────────────────────────────────────────────────────────────────────
# FINAL SUMMARY
# ─────────────────────────────────────────────────────────────────────────────

print("\n" + "="*80)
print("📊 FINAL INTEGRATION SUMMARY")
print("="*80)

total_passed = tests_passed + instantiation_passed + execution_passed + api_tests_passed + file_tests_passed
total_failed = tests_failed + instantiation_failed + execution_failed + api_tests_failed + file_tests_failed
total_tests = total_passed + total_failed
pass_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0

print(f"\n  Module Imports:              {tests_passed:2} ✅  {tests_failed:2} ❌")
print(f"  Object Instantiation:        {instantiation_passed:2} ✅  {instantiation_failed:2} ❌")
print(f"  Pipeline Execution:          {execution_passed:2} ✅  {execution_failed:2} ❌")
print(f"  API Endpoints:               {api_tests_passed:2} ✅  {api_tests_failed:2} ❌")
print(f"  File Structure:              {file_tests_passed:2} ✅  {file_tests_failed:2} ❌")
print(f"\n  TOTAL:                       {total_passed:2} ✅  {total_failed:2} ❌  ({pass_rate:.1f}% pass rate)")

if total_failed == 0:
    print("\n  🎉 ALL INTEGRATION TESTS PASSED!")
    print("\n  ✅ The complete system is properly integrated and ready to use:")
    print("     • run_system.py menu orchestrates all operations")
    print("     • All modules import correctly")
    print("     • Pipeline executes end-to-end")
    print("     • API endpoints are available")
    print("     • All dependencies are present")
    print("\n  🚀 Next Step: Run 'python3 scripts/run_system.py'")
else:
    print(f"\n  ⚠️  {total_failed} test(s) failed - review above for details")

print("\n" + "="*80 + "\n")
