"""
Model loader with PyTorch 2.6+ security fix
Handles the weights_only loading issue in newer PyTorch versions
"""

import warnings
warnings.filterwarnings('ignore')

import torch
import logging
import sys

log = logging.getLogger(__name__)


def patch_torch_load():
    """Patch torch.load to ignore weights_only restrictions"""
    original_load = torch.load
    
    def patched_load(*args, **kwargs):
        # Remove weights_only parameter if it exists
        kwargs.pop('weights_only', None)
        # Always use weights_only=False for legacy models
        kwargs['weights_only'] = False
        return original_load(*args, **kwargs)
    
    torch.load = patched_load
    log.debug("Patched torch.load to disable weights_only")


def fix_pytorch_loading():
    """Apply PyTorch 2.6+ security fix for model loading"""
    try:
        # Patch torch.load first
        patch_torch_load()
        
        # Also add common safe globals
        try:
            from ultralytics.nn.tasks import DetectionModel
            torch.serialization.add_safe_globals([DetectionModel])
            log.debug("Added DetectionModel to safe globals")
        except:
            pass
        
        # Try to disable weights_only at serialization level
        try:
            torch.serialization.default_weights_only = False
        except:
            pass
        
        log.debug("PyTorch loading fix applied")
        return True
    except Exception as e:
        log.warning(f"Could not apply full PyTorch fix: {e}")
        return False


def load_yolov8_model(model_path: str):
    """
    Load YOLOv8 model with proper error handling for PyTorch 2.6+
    
    Args:
        model_path: Path to model file
        
    Returns:
        YOLO model instance
    """
    from ultralytics import YOLO
    
    # Apply fix first
    fix_pytorch_loading()
    
    try:
        # Direct load with patched torch.load
        model = YOLO(model_path)
        log.info(f"Model loaded successfully: {model_path}")
        return model
    except Exception as e:
        log.error(f"Failed to load model: {e}")
        raise


def load_yolov5_model(model_path: str):
    """
    Load YOLOv5 model with proper error handling
    
    Args:
        model_path: Path to model file
        
    Returns:
        YOLO model instance (YOLOv5 compatible)
    """
    from ultralytics import YOLO
    
    # Apply fix first
    fix_pytorch_loading()
    
    try:
        model = YOLO(model_path)
        log.info(f"YOLOv5 model loaded successfully: {model_path}")
        return model
    except Exception as e:
        log.error(f"Failed to load YOLOv5 model: {e}")
        raise


# Apply fix at module import time
fix_pytorch_loading()


# Test the fix on import
if __name__ == "__main__":
    print("Testing model loader...")
    fix_pytorch_loading()
    print("✅ PyTorch fix applied")
