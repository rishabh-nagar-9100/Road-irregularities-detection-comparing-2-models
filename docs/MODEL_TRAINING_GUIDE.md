# 🎯 Model Training Guide (Academic Standard)

## ⚠️ CRITICAL: Data Partitioning (70/20/10 Split)

To ensure academic integrity and prevent **data leakage** (where similar road sections appear in both training and testing sets), this project enforces a **strictly disjoint 70/20/10 split**. 

Failure to use disjoint sets will result in artificially inflated mAP scores (~0.77). The verified research results (0.502 mAP) were obtained using this rigorous partitioning.

---

## 📊 Reference Performance (Verified Baseline)

| Metric | YOLOv8n (Speed) | YOLOv5s (Accuracy) |
| :--- | :--- | :--- |
| **mAP@0.5** | 0.461 | **0.502** |
| **mAP@0.5:0.95** | 0.201 | 0.221 |
| **Inference (ms)** | 3.1 | 5.3 |

### Per-Class Performance (YOLOv5s)

| Class | mAP@0.5 | Count (Test) | Reliability |
| :--- | :--- | :--- | :--- |
| **Pothole** | 0.411 | 249 | Moderate |
| **Crack** | 0.372 | 496 | Low (Noise Sensitive) |
| **Manhole** | 0.600 | 149 | **High** |

---

## 📂 Dataset Management

### 1. Structure (YOLO Format)
The directory structure MUST ensure physical separation of images:
```
datasets/road_data/
├── images/
│   ├── train/ (1,406 images)
│   ├── val/   (401 images)
│   └── test/  (202 images)
└── labels/
    ├── train/
    ├── val/
    └── test/
```

### 2. Verified YAML Configuration (`road_data.yaml`)
```yaml
path: ./datasets/road_data
train: images/train
val: images/val
test: images/test

nc: 3
names: ['pothole', 'crack', 'manhole']
```

---

## 🔧 Training Environment & Configuration

### Hardware & Software
- **GPU**: NVIDIA Tesla T4 (minimum 12GB VRAM)
- **Framework**: Ultralytics v8.1.0 or YOLOv5 (PyTorch 2.1+)
- **Resolution**: 640x640 (standard)

### Recommended Training Script
```python
from ultralytics import YOLO

# Load model (v8n or v5s)
model = YOLO('yolov8n.pt') 

# Train with academic hyperparameters
results = model.train(
    data='road_data.yaml',
    epochs=100,        # Increased from 50 for convergence
    imgsz=640,
    batch=16,
    patience=20,       # Early stopping
    augment=True,      # Enable Mosaic & Mixup
    overlap_mask=False # Important for bounding boxes
)
```

---

## 🚀 Advanced Optimization Techniques

### 1. Sliced Aided Hyper Inference (SAHI)
During inference on high-altitude UAV imagery, small cracks are often lost due to downsampling. 
**Recommendation**: Use slicing with `patch_size=640` and `overlap=0.2` to preserve feature density.

### 2. Contrast Normalization (CLAHE)
Aerial imagery varies significantly with sun angle.
**Implementation**: Apply `cv2.createCLAHE(clipLimit=2.0)` during the preprocessing stage to stabilize local contrast before feeding to the detector.

### 3. Geometric Filtering
To reduce the 58% false positive rate for cracks:
- **Aspect-Ratio Filter**: Discard predictions where `width/height < 1.6` (filters out circular textural noise).
- **Area Filter**: Discard detections `< 50 pixels` (removes sensor noise).

---

## 🔍 Troubleshooting & Common Errors

### 1. Data Leakage (The "High Accuracy Trap")
If your mAP is > 0.75 on this dataset, you likely have data leakage. Check if images from the same road sequence are split between `train` and `val`.

### 2. Low Manhole Recall in UAV Flight
The model learns from ground-level data. In nadir (top-down) flight, manholes look different.
**Fix**: Fine-tune specifically on a small subset of nadir-perspective imagery.

### 3. CUDA Out of Memory
Reduce batch size (`batch=8`) and disable `cache` in the training parameters.

---

**Status**: ✅ Research-Grade Pipeline Verified  
**Baseline Model**: YOLOv5s (Accuracy Mode)  
**Standard Split**: 70/20/10 Disjoint  
