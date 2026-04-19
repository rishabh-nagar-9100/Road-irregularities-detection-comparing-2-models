# 🚀 Quick Start Guide - Road Irregularity Detection System

## ⚡ 30-Second Setup

```bash
# Navigate to project
cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\ drone\ for\ Real-Time\ Object\ Detection/ADFRTOD

# Activate virtual environment
source venv/bin/activate

# Run the system
python3 scripts/run_system.py

# When prompted, select: 1 (Start Complete System)
```

**That's it!** ✨ The API will start at `http://localhost:8000` and the dashboard will open in your browser.

---

## 📋 Menu Options Explained

When you run `python3 scripts/run_system.py`, you'll see:

### 1️⃣ **Start Complete System** (API + Dashboard) ⭐ RECOMMENDED
- Starts the FastAPI backend server on port 8000
- Opens the dashboard in your default browser
- **Use this for**: Full end-to-end testing, image uploads, real-time detection

### 2️⃣ **Start API Server Only**
- Starts just the backend API without opening the dashboard
- Good for: API-only usage, testing with curl/Postman, headless deployments
- Access API docs at: http://localhost:8000/docs

### 3️⃣ **Open Dashboard Only**
- Opens the dashboard without starting a new API server
- **Prerequisite**: API server must already be running (from another terminal)
- Good for: Multiple browser windows, dashboard-only testing

### 4️⃣ **Run Test Detection**
- Executes the test detection script
- Loads a sample image and runs inference
- Good for: Quick verification, debugging

### 5️⃣ **Test Image Detection Example**
- Runs image detection example on provided sample
- Shows detection results with annotated output
- Good for: Feature demonstration

### 6️⃣ **Check System Status** ✅
- Verifies all dependencies are installed
- Checks all directories exist
- Validates all required files are present
- **Good for**: Troubleshooting, ensuring setup is complete

### 7️⃣ **Exit**
- Cleanly exits the menu

---

## 🌐 Accessing the System

Once running, access these endpoints:

### Dashboard (Web UI)
```
http://localhost:8000/dashboard
(or browser opens automatically)
```

### API Endpoints
```
Health Check:
  GET http://localhost:8000/health

Interactive API Docs (Swagger UI):
  GET http://localhost:8000/docs

Alternative API Docs (ReDoc):
  GET http://localhost:8000/redoc

Detect Image (upload & process):
  POST http://localhost:8000/detect

Get Results:
  GET http://localhost:8000/results
```

---

## 🔧 Key Features

### Detection Models
- **Primary**: YOLOv8n (5.2 MB, fastest, good for real-time)
- **Fallback**: YOLOv5 (17.6 MB, more accurate)

### Classes Detected
1. **Pothole** 🕳️ - Circular road damage
2. **Crack** 🔗 - Linear surface damage
3. **Manhole** 🚪 - Underground access covers

### Optimization Profiles
- **Baseline**: No optimization (baseline speed/accuracy)
- **Fast**: Lightweight optimizations (+2-3% mAP)
- **Balanced**: Default (recommended) (+6-9% mAP)
- **Accurate**: Maximum accuracy (+8-10% mAP)
- **Exhaustive**: All techniques enabled (+9-12% mAP)
- **Video**: Temporal optimizations for video sequences

---

## 📊 Example: Upload and Detect

### Using the Dashboard
1. Open http://localhost:8000
2. Click "Upload Image"
3. Select a road image
4. View detections in real-time
5. See severity ratings and GPS coordinates

### Using cURL
```bash
# Upload and detect
curl -X POST "http://localhost:8000/detect" \
  -F "file=@/path/to/road_image.jpg" \
  -F "confidence_threshold=0.5"

# Get results
curl "http://localhost:8000/results"
```

### Using Python
```python
import requests

# Upload image for detection
files = {'file': open('/path/to/image.jpg', 'rb')}
response = requests.post('http://localhost:8000/detect', files=files)
detections = response.json()

# Print results
for detection in detections:
    print(f"{detection['class']}: {detection['confidence']:.2%}")
```

---

## 🐛 Troubleshooting

### Issue: "Address already in use" on port 8000
```bash
# Kill any existing process
lsof -i :8000 -t | xargs kill -9

# Then retry
python3 scripts/run_system.py
```

### Issue: Dashboard not opening
```bash
# Check the file exists
ls -la dashboard/index.html

# Open manually
open http://localhost:8000/dashboard
```

### Issue: "Dependencies not installed"
```bash
# Install requirements
pip install -r requirements.txt

# Verify installation
python3 -c "import fastapi; import ultralytics; print('✅ OK')"
```

### Issue: Model loading errors
```bash
# Check model files
ls -lh models/

# Expected files:
# - road_defect_yolov8.pt (6.2 MB)
# - road_defect_yolov5.pt (17.6 MB)
# - yolov8n.pt (5.9 MB)
```

### Issue: Slow inference
- Use **Fast** optimization profile
- Ensure GPU is available (`nvidia-smi`)
- Check system resources

---

## 📁 Project Structure

```
ADFRTOD/
├── scripts/
│   ├── run_system.py          ← Main menu (START HERE)
│   ├── run_app.py             ← API server entry point
│   └── other utilities...
├── src/
│   ├── api/
│   │   └── main.py            ← FastAPI application
│   ├── detection/
│   │   └── detector.py        ← YOLOv8n/v5 inference
│   ├── optimizations/
│   │   ├── orchestrator.py    ← Optimization manager
│   │   ├── phase1_improvements.py
│   │   ├── phase2_enhancements.py
│   │   ├── phase3_advanced.py
│   │   └── phase4_temporal.py
│   ├── pipeline.py            ← Complete detection pipeline
│   ├── config.py              ← Configuration
│   └── other modules...
├── dashboard/
│   ├── index.html             ← Web UI
│   └── script.js              ← Frontend logic
├── models/
│   ├── road_defect_yolov8.pt  ← Primary model
│   ├── road_defect_yolov5.pt  ← Fallback model
│   └── yolov8n.pt            ← Base model
├── data/
│   ├── images/                ← Input images
│   ├── annotated/             ← Detection results
│   ├── uploads/               ← User uploads
│   └── videos/                ← Video input
└── requirements.txt           ← Dependencies
```

---

## 🎯 Common Tasks

### Run Full System (Recommended)
```bash
python3 scripts/run_system.py
# Select: 1
```

### Check Everything is Working
```bash
python3 scripts/run_system.py
# Select: 6 (System Status)
```

### Just Start the API
```bash
python3 scripts/run_app.py
# API runs at http://localhost:8000
```

### Open Dashboard Manually
```bash
open dashboard/index.html
# (Make sure API is running first)
```

### Test Detection on Sample Image
```bash
python3 scripts/run_system.py
# Select: 5 (Test Image Detection Example)
```

---

## 📚 Advanced Usage

### Using Custom Models
Edit `src/config.py`:
```python
YOLO_MODELS = {
    "speed": "models/custom_yolov8n.pt",
    "accuracy": "models/custom_yolov5.pt",
}
```

### Changing Detection Confidence
In dashboard or API:
```python
# API: set via query parameter
requests.post("http://localhost:8000/detect",
              params={"confidence_threshold": 0.45})

# Dashboard: slider in UI
```

### Accessing API Docs
```
http://localhost:8000/docs        (Swagger UI)
http://localhost:8000/redoc       (ReDoc)
```

---

## ✨ Tips & Tricks

1. **Use GPU**: Ensure CUDA is available for 10x faster inference
2. **Batch Processing**: Use `/batch` endpoint for multiple images
3. **Profiles**: Switch between profiles for speed vs accuracy
4. **Video Mode**: Upload videos for frame-by-frame detection
5. **Geotagging**: Add GPS coordinates for location tracking

---

## 🚨 Important Notes

- **First run** may take longer due to model loading (~10 seconds)
- **GPU required** for optimal performance (CPU falls back to slow mode)
- **Port 8000** must be available
- **Dashboard requires** modern browser (Chrome, Firefox, Safari, Edge)
- **Max file size** for uploads: 50MB (configurable)

---

## 📞 Support

### Check Logs
```bash
# API server logs
tail -f /tmp/adfrtod.log

# System verification
python3 scripts/run_system.py
# Select: 6
```

### Test API Connectivity
```bash
curl http://localhost:8000/health
# Should return JSON with status: "healthy"
```

### Verify Installation
```bash
python3 -c "
from src.pipeline import DetectionPipeline
from src.api.main import app
print('✅ All modules loaded successfully')
"
```

---

**Happy detecting! 🎉**

For issues or questions, check the project documentation or run the system status check.
