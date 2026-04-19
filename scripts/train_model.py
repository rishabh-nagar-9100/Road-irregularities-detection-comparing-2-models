#!/usr/bin/env python3
"""
Train YOLOv8 model on road defect dataset
"""

from ultralytics import YOLO
import torch
import sys
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("\n🔍 Checking requirements...")
    
    # Check PyTorch
    print(f"  PyTorch: {torch.__version__}")
    
    # Check CUDA
    if torch.cuda.is_available():
        print(f"  ✅ GPU Available: {torch.cuda.get_device_name(0)}")
        print(f"  CUDA Version: {torch.version.cuda}")
        return 0  # GPU device
    else:
        print("  ⚠️  No GPU detected. Training on CPU (will be slower)")
        response = input("  Continue with CPU? (y/n): ")
        if response.lower() != 'y':
            print("  Exiting...")
            sys.exit(0)
        return 'cpu'

def check_dataset():
    """Check if dataset exists"""
    dataset_yaml = Path('data/training_data/dataset.yaml')
    
    if not dataset_yaml.exists():
        print("\n❌ ERROR: Dataset not found!")
        print(f"   Expected: {dataset_yaml.absolute()}")
        print("\n📋 Please prepare your dataset first:")
        print("   1. Create data/training_data/ directory")
        print("   2. Add train/images/ and train/labels/")
        print("   3. Add val/images/ and val/labels/")
        print("   4. Create dataset.yaml configuration")
        print("\n📖 See TRAINING_TUTORIAL.md for detailed instructions")
        return False
    
    print(f"  ✅ Dataset config found: {dataset_yaml}")
    return True

def select_model_size():
    """Let user select model size"""
    print("\n🤖 Select YOLO model size:")
    print("  1. yolov8n (nano)   - Fastest, smallest (6.2MB)")
    print("  2. yolov8s (small)  - Balanced (21.5MB)")
    print("  3. yolov8m (medium) - Better accuracy (49.7MB)")
    print("  4. yolov8l (large)  - High accuracy (83.7MB)")
    print("  5. yolov8x (xlarge) - Best accuracy (130.5MB)")
    
    choice = input("\n  Enter choice (1-5) [default: 1]: ").strip()
    
    models = {
        '1': 'yolov8n.pt',
        '2': 'yolov8s.pt',
        '3': 'yolov8m.pt',
        '4': 'yolov8l.pt',
        '5': 'yolov8x.pt',
        '': 'yolov8n.pt'  # default
    }
    
    return models.get(choice, 'yolov8n.pt')

def get_training_config(device):
    """Get training configuration"""
    print("\n⚙️  Training Configuration:")
    
    # Default config
    config = {
        'data': 'data/training_data/dataset.yaml',
        'epochs': 100,
        'imgsz': 640,
        'batch': 16 if device == 0 else 8,  # Smaller batch for CPU
        'device': device,
        'patience': 50,
        'save': True,
        'project': 'runs/train',
        'name': 'road_defect_yolov8',
        'exist_ok': True,
        'pretrained': True,
        'optimizer': 'AdamW',
        'lr0': 0.01,
        'lrf': 0.01,
        'momentum': 0.937,
        'weight_decay': 0.0005,
        'warmup_epochs': 3,
        'box': 7.5,
        'cls': 0.5,
        'dfl': 1.5,
        'augment': True,
        'cache': True,
        'workers': 8 if device == 0 else 4,
        'verbose': True,
    }
    
    # Ask user if they want to modify
    print("\n  Quick training test or full training?")
    print("  1. Quick test (10 epochs, good for testing)")
    print("  2. Full training (100 epochs, recommended)")
    print("  3. Extended training (200 epochs, best accuracy)")
    
    choice = input("\n  Enter choice (1-3) [default: 2]: ").strip()
    
    if choice == '1':
        config['epochs'] = 10
        config['patience'] = 5
        print("  📝 Quick test mode: 10 epochs")
    elif choice == '3':
        config['epochs'] = 200
        config['patience'] = 100
        print("  📝 Extended training: 200 epochs")
    else:
        print("  📝 Full training: 100 epochs")
    
    # Display config
    print("\n  Configuration:")
    for key, value in config.items():
        print(f"    {key}: {value}")
    
    return config

def train_model(model_path: str, config: dict):
    """Train the model"""
    
    print("\n" + "=" * 60)
    print("🚀 STARTING TRAINING")
    print("=" * 60)
    
    # Load base model
    print(f"\n📦 Loading base model: {model_path}")
    model = YOLO(model_path)
    
    print("\n⏰ Training started... This may take a while.")
    print("   Monitor progress in the terminal.")
    print("   Press Ctrl+C to stop training early.\n")
    
    try:
        # Train
        results = model.train(**config)
        
        print("\n" + "=" * 60)
        print("✅ TRAINING COMPLETE!")
        print("=" * 60)
        
        # Print results
        print(f"\n📊 Final Results:")
        print(f"  Training completed successfully")
        
        # Model location
        best_model = Path('runs/train/road_defect_yolov8/weights/best.pt')
        last_model = Path('runs/train/road_defect_yolov8/weights/last.pt')
        
        print(f"\n💾 Trained models saved:")
        print(f"  Best: {best_model.absolute()}")
        print(f"  Last: {last_model.absolute()}")
        
        print(f"\n📋 Next steps:")
        print(f"  1. Copy best model to project:")
        print(f"     cp {best_model} models/road_defect_yolov8.pt")
        print(f"  2. Update src/config.py:")
        print(f"     MODEL_PATH = 'models/road_defect_yolov8.pt'")
        print(f"  3. Disable demo mode in src/pipeline.py:")
        print(f"     demo_mode=False")
        print(f"  4. Test your model:")
        print(f"     python examples/test_detection.py")
        
        return True
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
        print("  Partial training saved in runs/train/")
        return False
    except Exception as e:
        print(f"\n\n❌ Training failed with error:")
        print(f"  {str(e)}")
        return False

def main():
    """Main training function"""
    
    print("\n" + "=" * 60)
    print("     YOLO ROAD DEFECT DETECTION - MODEL TRAINING")
    print("=" * 60)
    
    # Check requirements
    device = check_requirements()
    
    # Check dataset
    if not check_dataset():
        sys.exit(1)
    
    # Select model
    model_path = select_model_size()
    
    # Get config
    config = get_training_config(device)
    
    # Confirm before starting
    print("\n" + "=" * 60)
    print("⚠️  Ready to start training")
    print("=" * 60)
    response = input("\nStart training now? (y/n): ")
    if response.lower() != 'y':
        print("Training cancelled.")
        sys.exit(0)
    
    # Train
    success = train_model(model_path, config)
    
    if success:
        print("\n🎉 Training completed successfully!")
        print("   Check TRAINING_TUTORIAL.md for next steps.")
    else:
        print("\n⚠️  Training did not complete successfully.")
        print("   Check errors above or see TRAINING_TUTORIAL.md")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("See TRAINING_TUTORIAL.md for help")
        sys.exit(1)
