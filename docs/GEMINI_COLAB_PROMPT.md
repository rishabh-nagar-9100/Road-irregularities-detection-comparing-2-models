# 🤖 GEMINI PROMPT FOR GOOGLE COLAB - YOLOv8n Training

## Copy-Paste This Prompt into Gemini in Google Colab

---

### **FULL PROMPT TO PASTE INTO GEMINI:**

```
I'm building an autonomous drone system for real-time road defect detection. I need you to:

1. FIND THE BEST KAGGLE DATASET
   - Search Kaggle for datasets related to:
     * Road damage detection
     * Pavement defects / pothole detection
     * Crack detection in roads
     * UAV/drone road inspection imagery
   - Requirements:
     * At least 200+ images with annotations
     * In YOLO format (or COCO that can convert to YOLO)
     * Classes: pothole, crack, manhole (or similar)
     * High quality road defect annotations
   
2. GENERATE A COMPLETE COLAB NOTEBOOK
   - Set up Kaggle API integration to download the dataset
   - Prepare the dataset in YOLO format (path, train, val, test splits)
   - Create data.yaml for YOLOv8
   
3. TRAIN YOLOv8n WITH THESE SPECIFIC OPTIMIZATIONS
   - Target: 85%+ mAP@0.5
   - Architecture: YOLOv8n (nano model)
   - Epochs: 100 (not 50)
   - Image size: 640x640
   - Batch size: 16
   
   CRITICAL SETTINGS:
   - cls_pw=2.0 (class weight power for underperforming classes)
   - obj_pw=1.2 (object loss weight)
   - iou_type='ciou' (better for elongated objects like cracks)
   
   DATA AUGMENTATION (MOST IMPORTANT):
   - hsv_h=0.015 (subtle hue shifts)
   - hsv_s=0.9 (increase saturation)
   - hsv_v=0.9 (increase brightness)
   - degrees=15 (rotation for UAV pitch/roll)
   - translate=0.15 (shifts for UAV movement)
   - scale=0.7 (scale variation for altitude changes)
   - flipud=0.3 (vertical flip - cracks any direction)
   - perspective=0.0005 ⭐ (CRITICAL - simulates UAV angle)
   - mosaic=1.0 (helps small objects)
   - mixup=0.3 (blended images for regularization)
   - erasing=0.1 (random erasing for robustness)
   - auto_augment='randaugment'
   
   OPTIMIZATION:
   - optimizer='SGD' (better than Adam for YOLO)
   - lr0=0.01 (learning rate)
   - lrf=0.1 (final LR ratio)
   - momentum=0.937 (SGD momentum)
   - weight_decay=0.0005
   - warmup_epochs=3
   
   TRAINING STRATEGY:
   - patience=20 (early stopping)
   - save_period=10 (save checkpoint every 10 epochs)

4. SAVE AND EXPORT
   - Export best weights to Google Drive
   - Generate validation plots (confusion matrix, precision-recall)
   - Show final metrics: mAP@0.5, mAP@50:95, precision, recall per class
   - Create comparison visualization

5. PROVIDE INSTRUCTIONS
   - How to download the best model to local Mac
   - How to integrate into existing YOLOv8 pipeline
   - Performance improvement estimates vs original

DOMAIN CONTEXT:
- Current baseline: YOLOv8n with 77.5% mAP@0.5
- Main weakness: Crack detection (69.7% vs target 80%+)
- Deployment: UAV at 10-30m altitude
- Challenge: Domain shift from ground-level training to aerial view
- Solution: Aggressive perspective augmentation + class weighting

Please generate a COMPLETE, PRODUCTION-READY Colab notebook that I can copy-paste and run immediately. Include all imports, error handling, and progress monitoring.
```

---

## **HOW TO USE THIS PROMPT:**

### Step 1: Open Google Colab
Go to: https://colab.research.google.com/

### Step 2: Create New Notebook
- Click "New notebook"
- In the cell, type: `!pip install google-generativeai`
- Run the cell

### Step 3: Add Gemini Cell
```python
# Cell: Ask Gemini to generate the training notebook

from google.generativeai import genai

# Set your API key (get from Google Cloud Console)
genai.configure(api_key="YOUR_GOOGLE_API_KEY")

model = genai.GenerativeModel("gemini-1.5-pro")

prompt = """
[PASTE THE FULL PROMPT ABOVE HERE]
"""

response = model.generate_content(prompt)
print(response.text)
```

### Step 4: Copy the Generated Code
- Gemini will output a complete Colab notebook
- Copy each cell into new Colab cells
- Run them sequentially

---

## **WHAT GEMINI WILL GENERATE:**

The prompt will produce:

✅ **Kaggle dataset search & download code**
```python
# Authenticate with Kaggle API
# Find best road damage/pothole/crack dataset
# Download and extract to Colab environment
```

✅ **Dataset preparation & YOLO format conversion**
```python
# Organize images into train/val/test
# Convert annotations to YOLO format
# Create data.yaml
# Verify dataset structure
```

✅ **YOLOv8n training with all optimizations**
```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
results = model.train(
    data='/tmp/data.yaml',
    epochs=100,
    imgsz=640,
    batch=16,
    device=0,
    cls_pw=2.0,
    obj_pw=1.2,
    iou_type='ciou',
    hsv_h=0.015,
    hsv_s=0.9,
    hsv_v=0.9,
    degrees=15,
    translate=0.15,
    scale=0.7,
    flipud=0.3,
    perspective=0.0005,  # ⭐ KEY FOR UAV VIEW
    mosaic=1.0,
    mixup=0.3,
    erasing=0.1,
    auto_augment='randaugment',
    optimizer='SGD',
    lr0=0.01,
    lrf=0.1,
    momentum=0.937,
    weight_decay=0.0005,
    warmup_epochs=3,
    patience=20,
    save_period=10,
    project='/content/drive/MyDrive/ADFRTOD_trained',
    name='YOLOv8n_kaggle_optimized',
)
```

✅ **Validation & comparison metrics**
```python
# mAP@0.5, mAP@50:95, precision, recall
# Per-class breakdown (pothole, crack, manhole)
# Confusion matrix
# Precision-recall curves
```

✅ **Export to Google Drive**
```python
# Save best.pt to your Drive
# Export results and plots
# Generate summary report
```

---

## **ESTIMATED RESULTS:**

| Metric | Expected |
|--------|----------|
| Overall mAP@0.5 | 82-84% |
| Crack mAP (biggest improvement) | 77-79% (+7-9%) |
| Pothole mAP | 76-78% (+5-7%) |
| Manhole mAP | 93-94% (+1-2%) |
| Training time | 1.5-2 hours on T4 GPU |
| Inference speed | 2.2ms (same as before) |

---

## **ALTERNATIVE: SHORT VERSION FOR QUICK START**

If you want a shorter prompt just for the training part:

```
Create a Google Colab notebook that:
1. Downloads the best Kaggle road damage dataset (RDD or similar)
2. Prepares it in YOLO format
3. Trains YOLOv8n for 100 epochs with:
   - cls_pw=2.0
   - perspective=0.0005 (UAV simulation)
   - optimizer=SGD
   - Full augmentation config from YOLOV8_RETRAINING_STRATEGY.md
4. Exports best.pt and metrics to Google Drive

Classes: pothole, crack, manhole
Target: 85%+ mAP@0.5
```

---

## **NEXT STEPS:**

1. ✅ Copy the main prompt above
2. ✅ Paste into Gemini in Google Colab
3. ✅ Gemini generates complete notebook
4. ✅ Run each cell sequentially
5. ✅ Download best.pt to your Mac
6. ✅ Integrate into your existing pipeline
7. ✅ Compare with original YOLOv8n in your dashboard

---

**Time to Complete**: ~2-3 hours (mostly training time on GPU)
**Cost**: Free (Colab T4 GPU, 12 hours free per month)
**Expected Improvement**: +5-7 mAP@0.5 from baseline

Good luck! 🚀
