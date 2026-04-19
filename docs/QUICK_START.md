# 🚀 Quick Start Guide

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- YOLOv11 (ultralytics)
- PyTorch & torchvision
- OpenCV
- FastAPI & Uvicorn
- And other required packages

## Step 2: Run the System

### Option A: Use the Interactive Menu (Recommended)

```bash
python run_system.py
```

This will show you a menu with options:
1. Start Complete System (API + Dashboard)
2. Start API Server Only
3. Open Dashboard Only
4. Run Test Detection
5. Test Image Detection Example
6. Check System Status
7. Exit

### Option B: Manual Start

**Start the API Server:**
```bash
python src/api/main.py
```

**Open the Dashboard:**
- Open `dashboard/index.html` in your browser
- Or visit: file:///path/to/ADFRTOD/dashboard/index.html

## Step 3: Test the System

### Test 1: Run Built-in Test
```bash
python examples/test_detection.py
```

### Test 2: Detect in Sample Image
```bash
python examples/test_image_detection.py
```

### Test 3: Use the Web Interface
1. Open dashboard (http://localhost or via file)
2. Make sure API is running (http://localhost:8000)
3. Upload an image of a damaged road
4. View detections on the map!

## 📝 Using Your Own Images

1. Place your UAV images in: `data/images/`
2. Modify the examples to point to your images
3. Or use the web dashboard to upload directly

## 🎯 Expected Output

When you upload an image with road damage, you'll get:

```json
{
  "class": "pothole",
  "severity": "high",
  "confidence": 0.91,
  "gps": {
    "latitude": 28.6139,
    "longitude": 77.2090
  },
  "timestamp": "2026-03-22T10:00:00"
}
```

## 🔧 API Endpoints

Once the server is running (http://localhost:8000):

- **POST /detect** - Upload image for detection
- **GET /results** - Get all detection results
- **GET /results/{id}** - Get specific result
- **GET /report** - Generate detection report
- **GET /stats** - Get statistics
- **GET /docs** - Interactive API documentation

## 📊 Dashboard Features

- 📤 Drag & drop image upload
- 🗺️ Interactive map with detection markers
- 📈 Real-time statistics
- 🎨 Color-coded severity levels (Red/Yellow/Green)
- 📍 GPS coordinates for each detection

## 🎓 Training Custom Model

If you have your own dataset:

```bash
python examples/train_custom_model.py
```

Dataset should be in YOLO format:
```
datasets/road_irregularities/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
└── labels/
    ├── train/
    ├── val/
    └── test/
```

## 🐛 Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### API server won't start
- Check if port 8000 is already in use
- Try: `lsof -i :8000` and kill the process
- Or change API_PORT in .env file

### No detections found
- The YOLOv11 model needs to be trained on road damage data
- For best results, use real UAV images of damaged roads
- Or train a custom model on your dataset

### Dashboard can't connect to API
- Make sure API server is running: `python src/api/main.py`
- Check browser console for errors (F12)
- Verify API URL in `dashboard/script.js`

## 📚 Next Steps

1. ✅ Get sample road damage images
2. ✅ Test detection on your images
3. ✅ Collect UAV footage of roads
4. ✅ Train custom model on your data
5. ✅ Deploy to edge device (Jetson Nano, etc.)

## 💡 Tips

- Use images with resolution 640x640 or higher
- Ensure good lighting conditions
- GPS coordinates can be real or simulated
- Check the examples/ folder for more usage patterns

## 🤝 Need Help?

- Check the main README.md
- Review code comments in src/
- Look at examples/ folder
- Check API docs at http://localhost:8000/docs
