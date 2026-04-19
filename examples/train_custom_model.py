"""
Example: Train custom YOLOv11 model on road damage dataset

This script shows how to train the model on your custom dataset.
Dataset should be in YOLO format:

datasets/road_irregularities/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
└── labels/
    ├── train/
    ├── val/
    └── test/

Each label file should contain: class_id x_center y_center width height (normalized)
"""

import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from ultralytics import YOLO
import yaml


def create_dataset_yaml():
    """Create dataset configuration file"""
    config = {
        'path': '../datasets/road_irregularities',
        'train': 'images/train',
        'val': 'images/val',
        'test': 'images/test',
        'nc': 4,
        'names': ['pothole', 'crack', 'rutting', 'depression']
    }
    
    config_path = Path(__file__).parent.parent / "datasets" / "road_irregularities.yaml"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    return str(config_path)


def train_model():
    """Train YOLOv11 model"""
    print("=" * 60)
    print("🚁 Training YOLOv11 for Road Irregularity Detection")
    print("=" * 60)
    
    # Create dataset config
    print("\n1. Creating dataset configuration...")
    dataset_yaml = create_dataset_yaml()
    print(f"✅ Dataset config created: {dataset_yaml}")
    
    # Check if dataset exists
    dataset_path = Path(__file__).parent.parent / "datasets" / "road_irregularities"
    if not dataset_path.exists():
        print("\n⚠️  Dataset not found!")
        print("\nTo train a custom model:")
        print("1. Download a road damage dataset (e.g., RDD2020)")
        print("2. Convert to YOLO format")
        print("3. Place in: datasets/road_irregularities/")
        print("4. Run this script again")
        print("\nDataset structure should be:")
        print("  datasets/road_irregularities/")
        print("    ├── images/")
        print("    │   ├── train/")
        print("    │   ├── val/")
        print("    │   └── test/")
        print("    └── labels/")
        print("        ├── train/")
        print("        ├── val/")
        print("        └── test/")
        return
    
    # Load model
    print("\n2. Loading YOLOv11 nano model...")
    model = YOLO('yolo11n.pt')
    print("✅ Model loaded")
    
    # Training parameters
    print("\n3. Starting training...")
    print("Training parameters:")
    print("  - Epochs: 100")
    print("  - Batch size: 16")
    print("  - Image size: 640")
    print("  - Device: auto (GPU if available)")
    
    try:
        # Train the model
        results = model.train(
            data=dataset_yaml,
            epochs=100,
            imgsz=640,
            batch=16,
            name='road_detection',
            pretrained=True,
            optimizer='Adam',
            verbose=True,
            seed=42,
            
            # Augmentation
            hsv_h=0.015,
            hsv_s=0.7,
            hsv_v=0.4,
            degrees=0.0,
            translate=0.1,
            scale=0.5,
            fliplr=0.5,
            mosaic=1.0,
            
            # Save
            save=True,
            save_period=10,
            
            # Early stopping
            patience=20,
        )
        
        print("\n✅ Training completed!")
        print(f"\nBest model saved at: {model.trainer.best}")
        print(f"Last model saved at: {model.trainer.last}")
        
        # Validate
        print("\n4. Validating model...")
        metrics = model.val()
        print(f"\nValidation Results:")
        print(f"  mAP50: {metrics.box.map50:.3f}")
        print(f"  mAP50-95: {metrics.box.map:.3f}")
        
        # Export model
        print("\n5. Exporting model...")
        model.export(format='onnx')
        print("✅ Model exported to ONNX format")
        
    except Exception as e:
        print(f"\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()


def main():
    """Main function"""
    print("\n📝 Important Notes:")
    print("  - Training requires a GPU for reasonable speed")
    print("  - Dataset must be in YOLO format")
    print("  - Training will take several hours depending on dataset size")
    print("  - Monitor training in runs/detect/road_detection/")
    
    response = input("\nContinue with training? (y/n): ")
    
    if response.lower() == 'y':
        train_model()
    else:
        print("\nTraining cancelled.")
        print("\nTo use the pre-trained model, it will be downloaded automatically")
        print("when you run detection for the first time.")


if __name__ == "__main__":
    main()
