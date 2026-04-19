# 📋 Project Documentation

## 📁 Project Structure

```
ADFRTOD/
├── src/                          # Source code
│   ├── detection/               # Detection module
│   │   ├── __init__.py
│   │   └── detector.py         # YOLOv8n detector (trained)
│   ├── severity/                # Severity estimation
│   │   ├── __init__.py
│   │   └── estimator.py        # Severity calculator
│   ├── geotagging/              # GPS tagging
│   │   ├── __init__.py
│   │   └── geotagger.py        # GPS handler
│   ├── api/                     # FastAPI backend
│   │   ├── __init__.py
│   │   └── main.py             # API server
│   ├── config.py                # Configuration
│   └── pipeline.py              # Complete pipeline
│
├── dashboard/                    # Web interface
│   ├── index.html               # Dashboard UI
│   └── script.js                # Frontend logic
│
├── examples/                     # Example scripts
│   ├── test_detection.py        # Test detection
│   ├── test_image_detection.py  # Image test
│   └── train_custom_model.py    # Training script
│
├── data/                        # Data directory
│   ├── images/                  # Input images
│   └── videos/                  # Input videos
│
├── models/                      # Model files
│   └── road_detector_v1.pt     # Trained YOLOv8n model
│
├── results/                     # Output results
│
├── requirements.txt             # Python dependencies
├── config.yaml                  # YOLO config
├── .env                         # Environment variables
├── run_system.py                # Main runner script
├── README.md                    # Main documentation
└── docs/                        # Documentation folder
```

## 🔧 Core Components

### 1. Detection Module (`src/detection/detector.py`)

**RoadDetector Class:**
- Loads YOLOv8-nano model (trained on road damage dataset)
- Detects road irregularities: **pothole**, **crack**, **manhole**
- Supports image and video input
- Returns bounding boxes, classes, and confidence scores
- Trained model achieves **mAP@0.5 = 0.775**

**Key Methods:**
```python
detector = RoadDetector(demo_mode=False)  # Use trained model
detections = detector.detect_image("path/to/image.jpg")
video_results = detector.detect_video("path/to/video.mp4")
```

### 2. Severity Estimator (`src/severity/estimator.py`)

**SeverityEstimator Class:**
- Calculates severity based on:
  - Bounding box area
  - Detection confidence
- Returns: "low", "medium", or "high"

**Severity Criteria:**
- **Low**: Small area (<5000px²) + low confidence (<0.6)
- **Medium**: Medium area or confidence
- **High**: Large area (>15000px²) or high confidence (>0.8)

**Usage:**
```python
estimator = SeverityEstimator()
severity = estimator.estimate_severity(detection)
```

### 3. GeoTagger (`src/geotagging/geotagger.py`)

**GeoTagger Class:**
- Attaches GPS coordinates to detections
- Supports real or simulated GPS
- Calculates distances between points
- Generates trajectory for video frames

**Usage:**
```python
geotagger = GeoTagger()
tagged = geotagger.add_gps(detection, lat=28.6139, lon=77.2090)
```

### 4. Detection Pipeline (`src/pipeline.py`)

**DetectionPipeline Class:**
- Integrates all modules
- End-to-end processing
- Image and video support

**Usage:**
```python
pipeline = DetectionPipeline(demo_mode=False)
results = pipeline.process_image("image.jpg", latitude=28.6139, longitude=77.2090)
```

### 5. API Server (`src/api/main.py`)

**FastAPI Backend:**

**Endpoints:**
- `POST /detect` - Upload and detect
- `GET /results` - Get all results
- `GET /results/{id}` - Get specific result
- `GET /report` - Generate report
- `GET /stats` - Get statistics
- `GET /health` - Health check

**Start Server:**
```bash
python src/api/main.py
# Server at http://localhost:8000
# Docs at http://localhost:8000/docs
```

### 6. Dashboard (`dashboard/`)

**Web Interface Features:**
- Drag & drop image upload
- Interactive map (Leaflet.js)
- Real-time statistics
- Color-coded severity markers
- Detection history

## 🎯 Detection Classes

| Class ID | Class Name | Description | mAP@0.5 | mAP@0.5:0.95 | Precision | Recall |
|----------|-----------|-------------|---------|---------------|-----------|--------|
| 0 | pothole | Holes in road surface | 0.710 | 0.365 | 0.693 | 0.638 |
| 1 | crack | Surface cracks/fractures | 0.697 | 0.383 | 0.694 | 0.622 |
| 2 | manhole | Utility access covers | 0.918 | 0.540 | 0.866 | 0.875 |

**Overall Performance:**
| Metric | Value |
|--------|-------|
| mAP@0.5 | **0.775** |
| mAP@0.5:0.95 | **0.430** |
| Precision | **0.751** |
| Recall | **0.712** |

## 📊 Output Format

```json
{
  "class": "pothole",
  "class_id": 0,
  "confidence": 0.91,
  "severity": "high",
  "bbox": {
    "x1": 100.5,
    "y1": 120.3,
    "x2": 250.8,
    "y2": 280.4,
    "width": 150.3,
    "height": 160.1,
    "area": 24048.03
  },
  "gps": {
    "latitude": 28.6139,
    "longitude": 77.2090,
    "altitude": null
  },
  "timestamp": "2026-03-22T10:00:00.123456"
}
```

## 🔄 Processing Flow

```
Input Image/Video
        ↓
[Detection Module]
  - YOLOv8n inference (2.2ms)
  - Bounding boxes
  - Class & confidence
  - Classes: pothole, crack, manhole
        ↓
[Severity Estimator]
  - Calculate area
  - Evaluate confidence
  - Assign severity
        ↓
[GeoTagger]
  - Add GPS coordinates
  - Add timestamp
        ↓
[Output/API/Storage]
  - JSON results
  - Database storage
  - Dashboard display
```

## 🎛️ Configuration

### Environment Variables (`.env`)

```env
# Model
MODEL_PATH=models/road_detector_v1.pt
CONFIDENCE_THRESHOLD=0.5
IOU_THRESHOLD=0.45

# API
API_HOST=0.0.0.0
API_PORT=8000

# GPS
DEFAULT_LATITUDE=28.6139
DEFAULT_LONGITUDE=77.2090

# Database (optional)
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=road_detection
```

### Model Configuration (`config.yaml`)

```yaml
# Dataset
nc: 3  # number of classes
names: ['pothole', 'crack', 'manhole']

# Training parameters (used during training)
epochs: 50
batch: 16
imgsz: 640

# Detection thresholds
conf_thres: 0.5
iou_thres: 0.45

# Severity thresholds
severity:
  low:
    area_max: 5000
    confidence_max: 0.6
  medium:
    area_max: 15000
    confidence_max: 0.8
  high:
    area_min: 15000
    confidence_min: 0.8
```

## 🧪 Testing

### Test 1: Basic Detection Test
```bash
python examples/test_detection.py
```
Tests the complete pipeline with sample data.

### Test 2: Image Detection
```bash
python examples/test_image_detection.py
```
Creates sample image and runs detection.

### Test 3: API Test
```bash
# Start server
python src/api/main.py

# In another terminal
curl -X POST "http://localhost:8000/detect" \
  -F "file=@test_image.jpg" \
  -F "latitude=28.6139" \
  -F "longitude=77.2090"
```

### Test 4: Web Dashboard
1. Start API server
2. Open `dashboard/index.html`
3. Upload test image
4. View results on map

## 📈 Performance

### YOLOv8 Nano (Trained Model):

| Metric | Value |
|--------|-------|
| **Model** | YOLOv8n (3,006,233 parameters) |
| **GFLOPs** | 8.1 |
| **Preprocess** | 0.7ms |
| **Inference** | 2.2ms |
| **Postprocess** | 1.2ms |
| **Total** | ~4.1ms (~244 FPS on Tesla T4) |
| **mAP@0.5** | 0.775 |
| **Precision** | 0.751 |
| **Recall** | 0.712 |

### Training Platform:
- **Google Colab** with Tesla T4 GPU (14,913 MiB)
- **Ultralytics** 8.4.28
- **PyTorch** 2.10.0+cu128

**System Requirements:**
- **Minimum:**
  - Python 3.8+
  - 4GB RAM
  - CPU only (slower)
  
- **Recommended:**
  - Python 3.9+
  - 8GB+ RAM
  - NVIDIA GPU with CUDA
  - 4GB+ VRAM

## 🚀 Deployment Options

### 1. Local Development
```bash
python run_system.py
```

### 2. Edge Device (Jetson Nano, etc.)
- Install PyTorch for Jetson
- Optimize model with TensorRT
- Use INT8 quantization

### 3. Cloud Deployment
- Deploy FastAPI with Docker
- Use load balancer
- Scale horizontally

### 4. Mobile Deployment
- Export to ONNX/TFLite
- Use mobile inference engines
- Optimize for battery life

## 🎓 Model Training Summary

The model was trained on Google Colab using the Road Damage Dataset from Kaggle.

### Dataset Details
- **Source**: Kaggle (lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes)
- **Total Images**: 2,009
- **Total Instances**: 4,737
- **Classes**: 3 (pothole: 1,261, crack: 2,519, manhole: 957)

### Training Configuration
```python
model = YOLO('yolov8n.pt')
results = model.train(
    data='/content/road_data.yaml',
    epochs=50,
    imgsz=640,
    batch=16,
    device=0,  # Tesla T4 GPU
    name='road_detector_v1'
)
```

### Final Validation Metrics
```
Class     Images  Instances      P          R      mAP50  mAP50-95
all       2009       4737      0.751      0.712      0.775       0.43
pothole    795       1261      0.693      0.638       0.71      0.365
crack     1375       2519      0.694      0.622      0.697      0.383
manhole    759        957      0.866      0.875      0.918       0.54
```

See [MODEL_TRAINING_GUIDE.md](MODEL_TRAINING_GUIDE.md) for complete training instructions.

## 🐛 Common Issues

### Issue 1: "Model not found"
**Solution:** Model downloads automatically on first run. If it fails:
```bash
# Download manually
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

### Issue 2: CUDA out of memory
**Solution:** Reduce batch size in config.yaml:
```yaml
batch: 8  # or even 4
```

### Issue 3: No detections found
**Solution:** 
- Use real road damage images
- Lower confidence threshold
- Ensure you're using the trained model (not COCO default)
- Set `demo_mode=False` in pipeline

### Issue 4: Import errors
**Solution:**
```bash
pip install -r requirements.txt --upgrade
```

## 📚 Resources

### Datasets
- **Road Damage Dataset (Kaggle)**: Used for this project's training
- **RDD2020**: Road Damage Dataset 2020
- **Custom**: Collect UAV imagery

### Papers
- YOLOv8: Ultralytics documentation
- Road damage detection: Various IEEE papers

### Tools
- **Roboflow**: Dataset annotation & conversion
- **LabelImg**: Image annotation tool
- **CVAT**: Video annotation
- **Google Colab**: Free GPU training

## 🔐 Security Notes

- API has no authentication (add for production)
- CORS enabled for all origins (restrict in production)
- No input validation on file size (add limits)
- Results stored in memory (use database)

## 📊 Monitoring

### Metrics to Track
- Detection count per class (pothole, crack, manhole)
- Average confidence score
- Severity distribution
- Processing time per image
- API response times

### Logging
All operations are logged. Check:
- API logs in terminal
- Error traces in results
- Detection history in `/results`

## 🤝 Contributing

To extend the system:
1. Fork the project
2. Create feature branch
3. Add your module in `src/`
4. Update documentation
5. Test thoroughly
6. Submit pull request

## 📄 License

MIT License - See LICENSE file for details.

## 📞 Support

For issues or questions:
1. Check documentation
2. Review examples/
3. Check API docs at /docs
4. Review error logs
