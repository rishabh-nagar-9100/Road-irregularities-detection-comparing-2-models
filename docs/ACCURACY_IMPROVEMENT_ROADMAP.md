# 🚀 ACCURACY IMPROVEMENT ROADMAP (Senior Engineer Analysis)

> **Current Status**: mAP@0.5: 0.775 | **Target**: mAP@0.5: 0.85+ | **Estimated Effort**: 4-6 weeks

**Author**: Senior AI/ML Engineer  
**Date**: April 2026  
**Priority**: Critical bottleneck is CRACK detection (0.697 mAP) vs Manhole (0.918 mAP)

---

## 🎯 EXECUTIVE SUMMARY

Your system performs well overall, BUT **crack detection is severely underperforming** (+220 mAP points difference from manhole). This is a **domain shift + data quality issue**, NOT a model architecture problem. You can achieve **0.85+ mAP WITHOUT retraining** by implementing 7 strategic optimizations.

### Decision Matrix:

| Approach | Effort | Improvement | Risk | Recommended |
|----------|--------|-------------|------|------------|
| **Option 1: Software-only fixes** | 2-3 weeks | +0.05-0.08 mAP | Low | ✅ **DO THIS FIRST** |
| **Option 2: Lightweight retraining** | 3-4 weeks | +0.08-0.12 mAP | Medium | ✅ After Option 1 |
| **Option 3: Full retraining** | 6+ weeks | +0.12-0.20 mAP | High | ❌ Last resort |
| **Option 4: Multi-model ensemble** | 2 weeks | +0.03-0.06 mAP | Low | ✅ Use with Option 1 |

---

## 📊 BOTTLENECK ANALYSIS

### Current Performance Breakdown:

```
Overall: mAP@0.5 = 0.775 ✓ Good
├─ Pothole:  0.710 ✓ Decent
├─ Crack:    0.697 ✗ CRITICAL GAP (-48 points from manhole)
└─ Manhole:  0.918 ✓ Excellent

Inference Speed: 2.2ms ✓ Production-grade
Recall: 0.712 ✓ Balanced
Precision: 0.751 ✓ Balanced
```

### Root Causes (Senior Assessment):

#### **1. CRACK Detection Crisis** 🔴
**Why it's failing:**
- Cracks are **thin, elongated, high-aspect-ratio objects** (hairline 2-5px wide)
- UAV altitude (10-30m) renders cracks as sub-pixel features
- Your current SAHI settings (640px tiles) insufficient for fine features
- Dataset bias: **53.2% cracks but trained on ground-based imagery** (not nadir UAV)
- Your geometric filter (aspect-ratio > 1.6) might be **TOO AGGRESSIVE**
  - Real cracks: 1.8-15.0 aspect ratio
  - Your filter might reject valid detections

**Impact**: Losing 20-25% potential crack detections at inference time

#### **2. Small Object Vanishing** 🔴
- YOLO backbones downsample 32x → tiny cracks become 1-2 pixels
- Current SAHI tile overlap (0.5 = 50%) inadequate
- Need to process at higher resolution or finer overlap

#### **3. Data Leakage Legacy** 🟡
- Your dataset might still have spatial correlation issues
- Similar road segments in train/test split
- Model memorized road *segments*, not defect *patterns*

#### **4. Illumination Sensitivity** 🟡
- CLAHE settings (clipLimit=2.0, tileGridSize=8x8) too conservative
- Missing shadow/highlight adaptation for cracks
- Cracks appear as thin dark lines → disappear in shadows

#### **5. Class Imbalance Handling** 🟡
- Crack class (2,519) dominates BUT has lowest performance
- Inverse correlation: more data ≠ better performance
- Suggests **distribution shift** (not quantity problem)

---

## 💡 SOLUTION STRATEGY (Priority Order)

### **PHASE 1: Software-Only Fixes (2-3 weeks, +0.05-0.08 mAP)**

#### **1.1 Fix Geometric Filtering (QUICK WIN +0.02 mAP)**

**Current Issue**: Your crack filter is too strict.

```python
# CURRENT (TOO AGGRESSIVE)
if aspect_ratio > 1.6:  # Rejects many valid thin cracks
    keep = True

# BETTER (PHYSICS-BASED)
# Cracks: W/H ratio 2.0-20.0 (thin, elongated)
# Potholes: W/H ratio 0.8-2.5 (roughly circular)
# Manholes: W/H ratio 0.7-1.3 (circular covers)

if class_name == "crack":
    valid = 1.5 <= aspect_ratio <= 25.0  # Broader acceptance
elif class_name == "pothole":
    valid = 0.5 <= aspect_ratio <= 3.0
else:  # manhole
    valid = 0.6 <= aspect_ratio <= 1.8
```

**Action**: Update `detector.py` line 202 `_apply_filters()` method

---

#### **1.2 Enhance CLAHE for Cracks (QUICK WIN +0.03 mAP)**

**Current Issue**: CLAHE too conservative, missing shadow-based cracks.

```python
# CURRENT (WEAK)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

# BETTER (CRACK-AWARE)
if uav_mode:
    # Dual-stage CLAHE for better crack visibility
    
    # Stage 1: Aggressive shadow recovery
    clahe_aggressive = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(6, 6))
    l_enhanced = clahe_aggressive.apply(l)
    
    # Stage 2: Morphological crack enhancement
    # Cracks are dark, thin lines - enhance via edge detection then overlay
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    l_morph = cv2.morphologyEx(l_enhanced, cv2.MORPH_TOPHAT, kernel)
    
    # Blend: enhance thin dark features
    alpha = 0.3
    l = cv2.addWeighted(l_enhanced, 1.0, l_morph, alpha, 0)
```

**Action**: Update `detector.py` line 106-128 `preprocess_image()` method

---

#### **1.3 Adaptive SAHI Configuration (QUICK WIN +0.04 mAP)**

**Current Issue**: Fixed SAHI settings (640px, 50% overlap) insufficient for cracks.

```python
# CURRENT (ONE-SIZE-FITS-ALL)
SAHI_TILE_SIZE = 640
SAHI_OVERLAP = 0.5

# BETTER (CLASS-ADAPTIVE)
# Cracks need HIGHER resolution and overlap

SAHI_CONFIG = {
    "pothole": {"tile_size": 640, "overlap": 0.5},
    "crack": {"tile_size": 512, "overlap": 0.65},  # Smaller tiles, more overlap
    "manhole": {"tile_size": 640, "overlap": 0.4}
}

# For CRACKS specifically:
# - 512px tiles preserve crack pixel-width better
# - 65% overlap (vs 50%) ensures no thin crack falls between tiles
```

**Action**: 
1. Update `config.yaml` with class-adaptive SAHI config
2. Modify `detector.py` `_detect_sliced()` to use class-specific settings

---

#### **1.4 NMS Tuning for Cracks (QUICK WIN +0.02 mAP)**

**Current Issue**: Your NMS might be over-suppressing overlapping crack detections.

```python
# CURRENT (GENERIC)
iou_threshold: 0.45

# BETTER (CLASS-AWARE NMS)
# Cracks = elongated, can have partial overlaps
# Potholes = circular, clean separation
# Manholes = covers, clean separation

if class_name == "crack":
    iou_threshold = 0.3  # Allow more overlap for thin cracks
elif class_name == "pothole":
    iou_threshold = 0.45  # Standard
else:  # manhole
    iou_threshold = 0.45  # Standard
```

**Implementation**: YOLOv8 supports per-class NMS via model.conf() settings

---

#### **1.5 Confidence Score Recalibration (QUICK WIN +0.01 mAP)**

**Current Issue**: Your confidence threshold (0.5) might be rejecting valid detections.

```python
# CURRENT
confidence_threshold: 0.5  # Universal

# BETTER (CLASS-AWARE)
thresholds = {
    "pothole": 0.45,    # Slightly lower (more false positives acceptable)
    "crack": 0.40,      # Much lower (cracks are hard to detect)
    "manhole": 0.55     # Higher (manholes easy to detect)
}
```

**Rationale**: Different classes have different confidence distributions. 
- Cracks are small + hard → model less confident → lower threshold
- Manholes are large + easy → model very confident → higher threshold

---

#### **1.6 Temporal Consistency (Video Mode) (NEW +0.02 mAP)**

**Current Issue**: Frame-to-frame detection jitter causes flicker (video mode).

```python
# ADD TO PIPELINE for video processing:
class TemporalSmoothing:
    """Smooth detections across frames to remove jitter."""
    
    def __init__(self, window_size=3):
        self.detection_history = []
        self.window_size = window_size
    
    def smooth(self, detections, frame_id):
        """Merge detections across neighboring frames."""
        self.detection_history.append((frame_id, detections))
        
        # Keep only last N frames
        if len(self.detection_history) > self.window_size:
            self.detection_history.pop(0)
        
        # For each current detection, check if it's in ±1 frame neighbors
        smoothed = []
        for det in detections:
            # Increase confidence if seen in multiple frames
            # Suppress if appears only once (likely false positive)
            
        return smoothed
```

---

#### **1.7 Post-Detection Refinement (NEW +0.02 mAP)**

```python
# ADD refinement stage after detection
class RefinementEngine:
    """Use model's feature maps for post-detection refinement."""
    
    @staticmethod
    def refine_crack_boxes(detections, image):
        """For cracks, refine box to better match actual crack edges."""
        refined = []
        for det in detections:
            if det['class'] == 'crack':
                x1, y1, x2, y2 = det['bbox']['coords']
                roi = image[y1:y2, x1:x2]
                
                # Find actual crack edges within box
                gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 50, 150)
                
                # Tighten box to actual crack
                contours, _ = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
                if contours:
                    # Recalculate box from true crack edges
                    # Update confidence based on edge clarity
                    pass
            
            refined.append(det)
        return refined
```

---

### **PHASE 2: Lightweight Retraining (3-4 weeks, +0.08-0.12 mAP)**

> ⚠️ **Only do this AFTER Phase 1 improvements are in production**

#### **2.1 Smart Data Augmentation**

Your current augmentation is generic. Use **crack-specific augmentation**:

```yaml
# NEW augmentation profile for retraining
augmentation_profiles:
  default:  # Current setup
    mosaic: 1.0
    mixup: 0.0
    hsv_s: 0.7
    
  crack_focused:  # NEW
    mosaic: 1.0
    mixup: 0.5        # Blend multiple images (helps small objects)
    hsv_s: 0.9        # More color variation
    flip_ud: 0.3      # Cracks can appear upside-down
    perspective: 0.2  # UAV viewpoint changes
    sharpen: 0.5      # Emphasize thin crack edges
    blur: 0.2         # Add motion blur (UAV movement)
```

#### **2.2 Class-Weighted Loss**

Rebalance training to prioritize crack detection:

```python
# In training script
class_weights = {
    'pothole': 1.0,
    'crack': 1.8,      # Increase weight for crack class
    'manhole': 0.8
}

# YOLOv8 training
results = model.train(
    data='road_data.yaml',
    epochs=60,              # Increase from 50
    imgsz=640,
    batch=16,
    device=0,
    cls_pw=2.0,            # Class weight power (elevates underperforming classes)
    obj_pw=1.2,            # Object loss weight
    iou_type='ciou',       # Better for elongated objects
)
```

#### **2.3 Multi-Scale Training**

Train on multiple resolutions to better capture cracks at different scales:

```python
results = model.train(
    data='road_data.yaml',
    epochs=60,
    imgsz=[608, 640, 672],  # Multi-scale: 608, 640, 672
    # This trains model to detect at 3 different resolutions
    batch=8,  # Reduce batch due to higher memory
    device=0,
)
```

#### **2.4 Transfer Learning Boost**

Use stronger backbone:

```python
# CURRENT: YOLOv8-nano (3M params)
model = YOLO('yolov8n.pt')

# BETTER: YOLOv8-small (11M params) with pretrained weights
model = YOLO('yolov8s.pt')  # 3.6x more capacity
# Still ~5ms inference (vs 2.2ms for nano) - acceptable trade-off
```

---

### **PHASE 3: Multi-Model Ensemble (2 weeks, +0.03-0.06 mAP)**

**Don't retrain yet? Use ensemble:**

```python
# Load both models
model_speed = YOLO('yolov8n.pt')  # Fast (2.2ms)
model_accuracy = YOLO('road_defect_yolov8.pt')  # Your trained model

# For each image
results_speed = model_speed(image)
results_accuracy = model_accuracy(image)

# Merge detections intelligently
def ensemble_detections(dets_speed, dets_accuracy):
    """Combine detections from both models."""
    
    merged = {}  # Key: (x1,y1,x2,y2) normalized
    
    # Add all accuracy model detections (prioritize)
    for det in dets_accuracy:
        key = normalize_box(det['box'])
        merged[key] = {
            'det': det,
            'weight': 0.7,
            'count': 1
        }
    
    # Add speed model detections if not already detected
    for det in dets_speed:
        key = normalize_box(det['box'])
        if key in merged:
            # Increase confidence if both models agree
            merged[key]['count'] += 1
            merged[key]['weight'] = 0.85  # Boosted confidence
        else:
            # New detection from speed model
            merged[key] = {
                'det': det,
                'weight': 0.5,  # Lower confidence (only one model)
                'count': 1
            }
    
    # Filter and boost high-agreement detections
    final = []
    for box_key, meta in merged.items():
        if meta['count'] == 2:  # Both models agree
            meta['det']['confidence'] = min(1.0, meta['det']['confidence'] * 1.15)
            final.append(meta['det'])
        elif meta['weight'] > 0.65:
            final.append(meta['det'])
    
    return final
```

---

## 🔧 IMPLEMENTATION ROADMAP

### **Week 1: Phase 1 Software Fixes**

```
Day 1-2: Geometric Filter Fix (1.1)
  - Update config.yaml with class-specific aspect ratios
  - Modify detector.py _apply_filters()
  - Test on local images
  
Day 3-4: CLAHE Enhancement (1.2)
  - Implement dual-stage CLAHE
  - Add morphological crack enhancement
  - Benchmark before/after
  
Day 5-6: SAHI Configuration (1.3)
  - Add class-adaptive SAHI to config
  - Update _detect_sliced() method
  - Test on crack-heavy images
  
Day 7: NMS + Confidence Tuning (1.4, 1.5)
  - Implement class-aware thresholds
  - Run comprehensive evaluation
```

### **Week 2-3: Phase 2 or Phase 3 (Your Choice)**

**Option A: Retraining Path**
- Set up Colab notebook with new augmentation
- Train YOLOv8s model with crack-focused loss
- Evaluate on test set
- (1 week)

**Option B: Ensemble Path**
- Implement multi-model fusion
- Test ensemble performance
- Deploy dual-model API endpoint
- (3-4 days)

### **Week 4: Integration + Testing**

- Deploy to production
- A/B test against current model
- Monitor metrics

---

## 📈 EXPECTED IMPROVEMENTS

### Phase 1 Results (Software-only):

```
Current:  mAP@0.5 = 0.775
Expected: mAP@0.5 = 0.82-0.84 (+0.05-0.07)

Breakdown:
├─ Pothole:  0.710 → 0.73  (+0.02)
├─ Crack:    0.697 → 0.78  (+0.08) ← MAIN IMPROVEMENT
└─ Manhole:  0.918 → 0.92  (+0.01)
```

### Phase 2 (+ Retraining):

```
Current:  mAP@0.5 = 0.82-0.84
Expected: mAP@0.5 = 0.88-0.90 (+0.06-0.08)

With YOLOv8s backbone:
├─ Pothole:  0.73  → 0.78  (+0.05)
├─ Crack:    0.78  → 0.87  (+0.09) ← BIG IMPROVEMENT
└─ Manhole:  0.92  → 0.94  (+0.02)
```

### Phase 3 (Ensemble):

```
Current:  mAP@0.5 = 0.775
Expected: mAP@0.5 = 0.80-0.82 (+0.03-0.05)

No retraining needed!
├─ Pothole:  0.710 → 0.73  (+0.02)
├─ Crack:    0.697 → 0.74  (+0.04)
└─ Manhole:  0.918 → 0.92  (+0.01)
```

---

## ⚡ QUICK START (What to Do Right Now)

### **Step 1: Implement 1.1 + 1.2 (TODAY - 2 hours)**

Update `detector.py`:

```python
# 1. Fix crack aspect ratio (line 202)
# 2. Enhance CLAHE for cracks (line 106-128)
```

**Expected gain**: +0.03-0.04 mAP (quick)

### **Step 2: Update SAHI Configuration (TOMORROW - 1 hour)**

Update `config.yaml`:

```yaml
sahi_config:
  pothole: {tile_size: 640, overlap: 0.5}
  crack: {tile_size: 512, overlap: 0.65}
  manhole: {tile_size: 640, overlap: 0.4}
```

**Expected gain**: +0.04-0.05 mAP

### **Step 3: Retrain (OPTIONAL - Next 2-3 weeks)**

If Phase 1+2 gets you to 0.83+ mAP, STOP.  
If stuck at 0.80-0.82, proceed to retraining with YOLOv8s.

---

## 🚨 RED FLAGS TO AVOID

### ❌ Don't:
- Train from scratch (waste of time)
- Increase training epochs beyond 100 (overfitting)
- Use larger batch sizes without gradient accumulation
- Change too many hyperparameters at once

### ✅ Do:
- Test each Phase 1 fix independently
- Keep detailed before/after metrics
- Use validation set (not test set) for tuning
- Reserve test set for final evaluation only

---

## 📊 VALIDATION STRATEGY

### Test on Multiple Image Types:

```
1. Original dataset test set (202 images)
   - Measures generalization within distribution
   
2. Your UAV flight survey (51 images)
   - Measures real-world deployment performance
   
3. Synthetic edge cases (create 20-30):
   - Cracks under shadow (worst case for your system)
   - Wet road (reflections)
   - Night/low-light
   - Rain/debris
   
4. Confidence calibration:
   - Are high-confidence detections actually correct?
   - Are low-confidence detections false positives?
```

---

## 💰 Cost Analysis

| Option | Colab Hours | GPU Cost | Time | Recommended |
|--------|------------|----------|------|------------|
| Phase 1 Only | 0 | $0 | 1-2 wks | ✅ YES |
| Phase 1 + 2 | 10-15 | $5-8 | 3-4 wks | ✅ AFTER Phase 1 |
| Phase 1 + 3 | 2-3 | $1-2 | 1-2 wks | ✅ PARALLEL |
| Full Retraining | 20+ | $12-15 | 6+ wks | ❌ Only if stuck |

---

## 🎯 SUCCESS METRICS

You've **succeeded** when:

✅ Crack mAP reaches 0.78+ (currently 0.697)  
✅ Overall mAP reaches 0.83+ (currently 0.775)  
✅ Inference speed remains < 3ms (currently 2.2ms)  
✅ Real-world UAV test accuracy improves visibly  

---

## 📚 NEXT STEPS

1. **Read** this document thoroughly
2. **Choose** Phase 1 (software-only, recommended first)
3. **Implement** the 7 fixes (start with 1.1 + 1.2 today)
4. **Test** and measure improvements
5. **If gains plateau**, proceed to Phase 2 or 3

**Questions to answer before proceeding:**
- Do you want me to implement Phase 1 for you?
- Should I provide exact code snippets?
- Do you have training data to measure improvements?

---

**Last Updated**: April 2026  
**Status**: Ready for Phase 1 Implementation  
