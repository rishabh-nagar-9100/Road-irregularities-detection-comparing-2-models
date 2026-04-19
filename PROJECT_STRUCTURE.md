# Project Structure Guide

## Directory Organization

```
ADFRTOD/
├── 📄 Core Configuration & Entry Points
│   ├── README.md                     Main documentation
│   ├── INSTALLATION.md               Setup guide
│   ├── LICENSE                       MIT License
│   ├── requirements.txt              Python dependencies
│   ├── .env.example                  Environment template
│   └── .gitignore                    Git exclusions
│
├── 📁 src/ - Core Application Code
│   ├── __init__.py
│   ├── config.py                     Configuration loader
│   ├── pipeline.py                   Main orchestrator
│   │
│   ├── api/                          REST API
│   │   ├── __init__.py
│   │   ├── main.py                   FastAPI app
│   │   └── routes/                   API endpoints
│   │
│   ├── detection/                    Object Detection
│   │   ├── __init__.py
│   │   ├── detector.py               YOLOv8 inference
│   │   └── utils.py                  Detection utilities
│   │
│   ├── severity/                     Damage Assessment
│   │   ├── __init__.py
│   │   └── estimator.py              Severity classifier
│   │
│   ├── geotagging/                   Location Services
│   │   ├── __init__.py
│   │   └── geotagger.py              GPS integration
│   │
│   ├── storage/                      Data Storage
│   │   ├── __init__.py
│   │   └── database.py               Database operations
│   │
│   └── optimizations/                Performance Tuning
│       ├── __init__.py
│       └── clahe.py                  Image enhancement
│
├── 📁 dashboard/ - Web Interface
│   ├── index.html                    Main UI
│   ├── style.css                     Styling
│   └── script.js                     Frontend logic
│
├── 📁 scripts/ - Utility Scripts
│   ├── run_system.py                 Interactive launcher
│   ├── run_app.py                    API server starter
│   ├── verify_setup.py               Environment checker
│   ├── prepare_dataset.py            Data preparation
│   ├── train_model.py                Training helper
│   └── setup_venv.sh                 Virtual env setup
│
├── 📁 tests/ - Testing Suite
│   ├── test_system.py                System tests
│   ├── test_detection.py             Detection tests
│   ├── test_api_direct.py            API tests
│   └── test_phase1.py                Phase 1 validation
│
├── 📁 docs/ - Documentation
│   ├── INDEX.md                      Doc navigation
│   ├── QUICK_START.md                Getting started
│   ├── ARCHITECTURE.md               System design
│   ├── DOCUMENTATION.md              Full reference
│   ├── MODEL_TRAINING_GUIDE.md       Training guide
│   ├── API_REFERENCE.md              API docs
│   ├── PHASE1_IMPLEMENTATION_STATUS.md
│   ├── ACCURACY_IMPROVEMENT_ROADMAP.md
│   └── IEEE_Paper_Final.md           Research paper
│
├── 📁 models/ - Pre-trained Models
│   ├── road_defect_yolov8.pt         Main detection model
│   ├── road_defect_yolov5.pt         Alternative model
│   └── yolov8n.pt                    Backbone model
│
├── 📁 config/ - Configuration Files
│   ├── config.yaml                   Main config
│   └── config_phase1.yaml            Phase 1 config
│
├── 📁 data/ - Input/Output Data
│   ├── images/                       Sample images
│   ├── videos/                       Sample videos
│   ├── uploads/                      User uploads
│   └── annotated/                    Annotated data
│
├── 📁 examples/ - Example Scripts
│   ├── test_detection.py             Detection example
│   ├── test_image_detection.py       Image processing
│   ├── train_custom_model.py         Training example
│   └── sample_road.jpg               Sample image
│
├── 📁 results/ - Generated Results
│   ├── confusion_matrix_normalized.png
│   ├── per_class_metrics.png
│   └── phase1_test_results.json
│
├── 📁 logs/ - System Logs
│   └── *.log                         Log files
│
└── 📁 storage/ - Data Storage
    └── detection_results.json        Detection outputs
```

## Key Files Description

### Core Application
- **`src/pipeline.py`** - Main orchestrator, coordinates detection, severity, geotagging
- **`src/config.py`** - Configuration management and loading
- **`src/detection/detector.py`** - YOLOv8 model inference
- **`src/api/main.py`** - FastAPI REST server

### Entry Points
- **`run_system.py`** - Interactive menu for testing
- **`run_app.py`** - Start API server
- **`scripts/verify_setup.py`** - Check installation

### Configuration
- **`.env`** - Runtime environment variables
- **`config/config.yaml`** - YOLO model configuration
- **`.env.example`** - Template for .env file

### Documentation
- **`README.md`** - Project overview and quick start
- **`INSTALLATION.md`** - Installation instructions
- **`docs/QUICK_START.md`** - Usage examples
- **`docs/ARCHITECTURE.md`** - System design details

### Testing
- **`tests/test_system.py`** - Full system tests
- **`tests/test_detection.py`** - Detection component tests

## File Organization Principles

### ✅ What Goes Where

| Type | Location |
|------|----------|
| Python modules | `src/` |
| Configuration files | `config/` |
| Web frontend | `dashboard/` |
| Executable scripts | `scripts/` |
| Test files | `tests/` |
| Documentation | `docs/` |
| ML models | `models/` |
| Input data | `data/` |
| Generated results | `results/` |
| Logs | `logs/` |

### ✅ Naming Conventions

- **Modules**: `lowercase_with_underscores.py`
- **Classes**: `PascalCase`
- **Functions**: `lowercase_with_underscores()`
- **Constants**: `UPPERCASE_WITH_UNDERSCORES`
- **Config files**: `config.yaml`

## Getting Started

1. Review [`INSTALLATION.md`](INSTALLATION.md) for setup
2. Check [`docs/QUICK_START.md`](docs/QUICK_START.md) for usage
3. Explore [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for system design
4. Read [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) for API details
