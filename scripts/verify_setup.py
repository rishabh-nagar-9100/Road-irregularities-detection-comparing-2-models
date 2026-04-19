"""
Setup verification and quick test script
"""
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def check_python_version():
    """Check Python version"""
    print_header("Checking Python Version")
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version is compatible")
        return True
    else:
        print("❌ Python 3.8 or higher is required")
        return False


def check_dependencies():
    """Check if all dependencies are installed"""
    print_header("Checking Dependencies")
    
    packages = [
        ('ultralytics', 'YOLOv11'),
        ('torch', 'PyTorch'),
        ('cv2', 'OpenCV'),
        ('fastapi', 'FastAPI'),
        ('uvicorn', 'Uvicorn'),
        ('numpy', 'NumPy'),
        ('PIL', 'Pillow'),
    ]
    
    all_installed = True
    
    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name:20} - Installed")
        except ImportError:
            print(f"❌ {name:20} - NOT INSTALLED")
            all_installed = False
    
    return all_installed


def check_project_structure():
    """Check if project structure is correct"""
    print_header("Checking Project Structure")
    
    root = Path(__file__).parent
    
    required_dirs = [
        'src',
        'src/detection',
        'src/severity',
        'src/geotagging',
        'src/api',
        'dashboard',
        'examples',
        'data',
        'models',
        'results',
    ]
    
    required_files = [
        'requirements.txt',
        'config.yaml',
        '.env',
        'src/pipeline.py',
        'src/api/main.py',
        'dashboard/index.html',
        'dashboard/script.js',
        'run_system.py',
    ]
    
    all_present = True
    
    print("\nDirectories:")
    for dir_path in required_dirs:
        full_path = root / dir_path
        if full_path.exists():
            print(f"✅ {dir_path}")
        else:
            print(f"❌ {dir_path} - MISSING")
            all_present = False
    
    print("\nFiles:")
    for file_path in required_files:
        full_path = root / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            all_present = False
    
    return all_present


def test_imports():
    """Test if project modules can be imported"""
    print_header("Testing Module Imports")
    
    # Add src to path
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    
    modules = [
        ('config', 'Configuration'),
        ('detection.detector', 'RoadDetector'),
        ('severity.estimator', 'SeverityEstimator'),
        ('geotagging.geotagger', 'GeoTagger'),
        ('pipeline', 'DetectionPipeline'),
    ]
    
    all_imported = True
    
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"✅ {description:25} - OK")
        except ImportError as e:
            print(f"❌ {description:25} - FAILED")
            print(f"   Error: {e}")
            all_imported = False
    
    return all_imported


def test_basic_functionality():
    """Test basic functionality"""
    print_header("Testing Basic Functionality")
    
    try:
        # Add src to path
        src_path = Path(__file__).parent / "src"
        sys.path.insert(0, str(src_path))
        
        # Test pipeline initialization
        print("Testing pipeline initialization...")
        from pipeline import DetectionPipeline
        
        pipeline = DetectionPipeline()
        print("✅ Pipeline initialized successfully")
        
        # Test sample detection
        print("\nTesting sample detection...")
        test_detection = {
            "class": "pothole",
            "confidence": 0.85,
            "bbox": {
                "x1": 100,
                "y1": 100,
                "x2": 200,
                "y2": 200,
                "width": 100,
                "height": 100,
                "area": 10000
            }
        }
        
        # Add severity
        det_with_severity = pipeline.severity_estimator.estimate_batch([test_detection])
        print(f"✅ Severity estimation: {det_with_severity[0]['severity']}")
        
        # Add GPS
        final_result = pipeline.geotagger.add_gps_batch(det_with_severity)
        print(f"✅ GPS tagging: {final_result[0]['gps']['latitude']}, {final_result[0]['gps']['longitude']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def print_summary(results):
    """Print summary of checks"""
    print_header("SUMMARY")
    
    checks = [
        ("Python Version", results['python']),
        ("Dependencies", results['dependencies']),
        ("Project Structure", results['structure']),
        ("Module Imports", results['imports']),
        ("Basic Functionality", results['functionality']),
    ]
    
    all_passed = all(result for _, result in checks)
    
    for check_name, passed in checks:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{check_name:25} {status}")
    
    print("\n" + "=" * 60)
    
    if all_passed:
        print("✅ ALL CHECKS PASSED - System is ready to use!")
        print("=" * 60)
        print("\n📝 Next Steps:")
        print("  1. Run: python run_system.py")
        print("  2. Or: python src/api/main.py")
        print("  3. Or: python examples/test_detection.py")
        print("\n📚 Documentation:")
        print("  - Quick Start: QUICK_START.md")
        print("  - Full Docs: DOCUMENTATION.md")
        print("  - README: README.md")
    else:
        print("❌ SOME CHECKS FAILED - Please fix the issues above")
        print("=" * 60)
        print("\n💡 Common Fixes:")
        print("  - Install dependencies: pip install -r requirements.txt")
        print("  - Check project structure")
        print("  - Ensure Python 3.8+ is installed")
        print("  - Run: ./INSTALL.sh (for automated setup)")
    
    print()
    return all_passed


def main():
    """Main verification function"""
    print()
    print("🚁" * 30)
    print("   ROAD IRREGULARITY DETECTION SYSTEM")
    print("              SETUP VERIFICATION")
    print("🚁" * 30)
    
    results = {
        'python': check_python_version(),
        'dependencies': check_dependencies(),
        'structure': check_project_structure(),
        'imports': test_imports(),
        'functionality': test_basic_functionality(),
    }
    
    success = print_summary(results)
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
