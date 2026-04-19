# Installation Guide

## Prerequisites

- **Python**: 3.8 or higher
- **RAM**: 8GB minimum (16GB recommended)
- **Disk Space**: 2GB for models and dependencies
- **OS**: Linux, macOS, or Windows

## Quick Installation

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/ADFRTOD.git
cd ADFRTOD
```

### 2. Create Virtual Environment
```bash
# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Verify Installation
```bash
python scripts/verify_setup.py
```

### 5. Configure Environment
```bash
# Copy example config
cp .env.example .env

# Edit .env with your settings (optional)
nano .env
```

## Running the System

### Option 1: Interactive Menu
```bash
python run_system.py
```

### Option 2: Start API Server
```bash
python scripts/run_app.py
```

The API will be available at: `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs`

### Option 3: Run Tests
```bash
pytest tests/
```

## Docker Installation (Optional)

```bash
docker build -t adfrtod:latest .
docker run -p 8000:8000 adfrtod:latest
```

## Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution**: Ensure virtual environment is activated and dependencies are installed.
```bash
pip install -r requirements.txt
```

### Issue: "CUDA not found"
**Solution**: CPU-only mode will be used. For GPU support, install CUDA 11.8+ and run:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Port 8000 already in use
**Solution**: Change API_PORT in `.env` file
```bash
API_PORT=8001
```

## Performance Optimization

### For CPU-only systems:
- Use smaller batch sizes (4-8)
- Reduce input resolution
- Enable model quantization

### For GPU systems:
- Ensure CUDA 11.8+ is installed
- Set `DEMO_MODE=true` for testing
- Monitor GPU memory with `nvidia-smi`

## Next Steps

- See [`docs/QUICK_START.md`](docs/QUICK_START.md) for usage examples
- Check [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for system design
- Review [`docs/MODEL_TRAINING_GUIDE.md`](docs/MODEL_TRAINING_GUIDE.md) for training custom models
