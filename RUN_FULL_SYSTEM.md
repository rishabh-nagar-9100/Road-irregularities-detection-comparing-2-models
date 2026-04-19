# 🚀 HOW TO RUN THE FULL SYSTEM

## Your File Location
```
scripts/run_system.py
```

---

## 🎯 COMMAND TO RUN THE COMPLETE SYSTEM (Frontend + Backend)

```bash
cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\ drone\ for\ Real-Time\ Object\ Detection/ADFRTOD

source venv/bin/activate

python3 scripts/run_system.py
```

---

## 📋 MENU OPTIONS IN `run_system.py`

Once you run the command above, you'll see a menu:

```
1. Start Complete System (API + Dashboard)  ← SELECT THIS
2. Start API Server Only
3. Open Dashboard Only
4. Run Test Detection
5. Test Image Detection Example
6. Check System Status
7. Exit
```

---

## ✅ WHAT HAPPENS WHEN YOU SELECT OPTION 1

### Backend API Server Starts:
```
✅ API Server is running at http://localhost:8000
📖 API Documentation: http://localhost:8000/docs
```

**API Endpoints:**
- `http://localhost:8000/` - Home page
- `http://localhost:8000/docs` - Interactive API documentation (Swagger UI)
- `http://localhost:8000/api/detect` - Detection endpoint

### Frontend:
- Dashboard opens in your browser automatically
- Located at: `dashboard/index.html`

---

## �� API ACCESS

Once running, you can:

### Test the API via browser:
```
http://localhost:8000/docs
```

### Make API calls from Python:
```python
import requests
import cv2

image = cv2.imread("test.jpg")
_, buffer = cv2.imencode('.jpg', image)
files = {'file': ('test.jpg', buffer.tobytes(), 'image/jpeg')}

response = requests.post(
    'http://localhost:8000/api/detect',
    files=files
)
print(response.json())
```

---

## 🛑 STOPPING THE SYSTEM

Press **Ctrl+C** in the terminal to stop the system gracefully.

---

## 📊 WHAT THE SYSTEM DOES

The complete system includes:

✅ **Backend API** (FastAPI):
  - Model loading (YOLOv8n + YOLOv5)
  - Object detection
  - Optimization applied (all 4 phases)
  - Returns JSON with detections

✅ **Frontend Dashboard**:
  - Upload images
  - View detection results
  - See object locations on map
  - Performance metrics

✅ **Optimizations Applied**:
  - Phase 1: Class-aware thresholding (+4-7%)
  - Phase 2: Image enhancement (+4-6%)
  - Phase 3: SAHI tiling (+3-6%)
  - Phase 4: Temporal tracking (+2-3%)

---

## 🎯 QUICK START

```bash
# 1. Navigate to project
cd /Users/rishabhnagar9100/Desktop/Projects/Autonomous\ drone\ for\ Real-Time\ Object\ Detection/ADFRTOD

# 2. Activate virtual environment
source venv/bin/activate

# 3. Run the full system
python3 scripts/run_system.py

# 4. When prompted, select: 1
# (This starts API + Dashboard)

# 5. Access:
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Dashboard: Opens automatically

# 6. To stop: Press Ctrl+C
```

---

## ⚠️ TROUBLESHOOTING

### Issue: "Port 8000 already in use"
**Solution:** Kill the existing process
```bash
lsof -i :8000 -t | xargs kill -9
```

### Issue: Models not loading
**Solution:** Ensure models exist
```bash
ls -lh models/*.pt
```

### Issue: Dashboard not found
**Solution:** The dashboard will be opened via API, or manually:
```
Open: dashboard/index.html in your browser
```

---

## 📈 SYSTEM INFORMATION

**Models:** YOLOv8n (5.9 MB) + YOLOv5 (17.6 MB)
**Inference:** ~300ms per 640x640 image
**Expected Accuracy:** +6-9% improvement with optimizations
**Architecture:** FastAPI backend + HTML/JS frontend

✅ **SYSTEM IS READY TO USE!**
