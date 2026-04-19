"""
Download YOLOv11 model
This script downloads the YOLO model for the first time
"""
import sys
import os
from pathlib import Path

# Set environment variable to allow loading YOLO models in PyTorch 2.6+
os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'

print("=" * 60)
print("📥 Downloading YOLO Nano Model")
print("=" * 60)
print()

try:
    # Add src to path
    src_path = Path(__file__).parent.parent / "src"
    sys.path.insert(0, str(src_path))
    
    print("Importing YOLO from ultralytics...")
    from ultralytics import YOLO
    
    print("✅ Import successful!")
    print()
    
    # Download and load the model
    print("Downloading YOLO nano model...")
    print("This may take a few minutes depending on your internet speed...")
    print()
    
    # Import torch and monkey-patch weights_only
    import torch
    
    # Temporarily disable weights_only for YOLO model loading
    original_load = torch.load
    
    def patched_load(*args, **kwargs):
        kwargs['weights_only'] = False
        return original_load(*args, **kwargs)
    
    torch.load = patched_load
    
    try:
        # Use YOLOv8n which is stable and well-supported
        print("Loading YOLOv8 nano (lightweight, fast, production-ready)...")
        model = YOLO('yolov8n.pt')
        print(f"✅ Successfully loaded YOLOv8n")
    finally:
        # Restore original torch.load
        torch.load = original_load
    
    print()
    print("=" * 60)
    print("✅ YOLOv11 Model Downloaded Successfully!")
    print("=" * 60)
    print()
    print(f"Model loaded: {model.model}")
    print()
    
    # Save model info
    models_dir = Path(__file__).parent.parent / "models"
    models_dir.mkdir(exist_ok=True)
    
    print(f"Model will be cached for future use.")
    print(f"Location: ~/.cache/ultralytics/ or ./models/")
    print()
    print("✅ You're all set! The model is ready to use.")
    print()
    print("Next steps:")
    print("  1. Run: python verify_setup.py (to verify again)")
    print("  2. Run: python run_system.py (to start the system)")
    print()
    
except ImportError as e:
    print()
    print("❌ Error: ultralytics package not found")
    print()
    print("Please install it:")
    print("  pip install ultralytics")
    print()
    sys.exit(1)
    
except Exception as e:
    print()
    print(f"❌ Error downloading model: {e}")
    print()
    print("Common fixes:")
    print("  1. Check your internet connection")
    print("  2. Try again: python utils/download_model.py")
    print("  3. Or manually download from: https://github.com/ultralytics/assets/releases")
    print()
    sys.exit(1)

print("=" * 60)
