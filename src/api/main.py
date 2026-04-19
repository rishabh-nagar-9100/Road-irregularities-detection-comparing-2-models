"""
FastAPI backend — v2 (production-grade)

Upgrades:
- Persistent JSON-file storage (replaces in-memory list)
- Saves uploaded images to data/uploads/
- Generates & saves annotated images to data/annotated/
- Serves dashboard + static assets via FastAPI
- Batch upload endpoint (/batch)
- Configurable confidence threshold per request
- Structured logging
"""
import logging
import time
import uuid
import asyncio
import sys
from functools import partial
from datetime import datetime
from pathlib import Path
from typing import Optional, List

import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware

# Fix import paths
_src_dir = Path(__file__).parent
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from src.pipeline import DetectionPipeline
from src.storage.db import ResultStore
from src.config import (
    API_HOST, API_PORT, UPLOADS_DIR, ANNOTATED_DIR,
    CONFIDENCE_THRESHOLD, MAX_CONCURRENT_REQUESTS,
)

log = logging.getLogger(__name__)

# ── App init ───────────────────────────────────────────────
app = FastAPI(
    title="Road Irregularity Detection API",
    description="UAV-based road damage detection using YOLOv8n (3 classes: pothole, crack, manhole)",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Rate Limiter
class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method == "POST":
            client_ip = request.client.host
            now = time.time()
            if client_ip in client_last_request:
                if now - client_last_request[client_ip] < RATE_LIMIT_SECONDS:
                    return JSONResponse(status_code=429, content={"error": "Rate limit exceeded. Too many requests."})
            client_last_request[client_ip] = now
        return await call_next(request)

app.add_middleware(RateLimitMiddleware)

# Pipeline + storage
pipeline = DetectionPipeline()
store = ResultStore()

# ── Inference Queue ──
inference_semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

# ── Rate Limiting (Simple) ──
client_last_request = {}
RATE_LIMIT_SECONDS = 0.5  # Max 2 requests per second per IP

# ── Static file serving ────────────────────────────────────
ROOT_DIR = Path(__file__).parent.parent.parent
DASHBOARD_DIR = ROOT_DIR / "dashboard"

# Serve uploaded/annotated images
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")
app.mount("/annotated", StaticFiles(directory=str(ANNOTATED_DIR)), name="annotated")

# Serve dashboard as static site
if DASHBOARD_DIR.exists():
    app.mount("/dashboard", StaticFiles(directory=str(DASHBOARD_DIR), html=True), name="dashboard")


# ── Helpers ────────────────────────────────────────────────
def _save_image(image: np.ndarray, directory: Path, prefix: str = "") -> str:
    """Save image to disk, return filename."""
    fname = f"{prefix}{uuid.uuid4().hex[:8]}.jpg"
    path = directory / fname
    cv2.imwrite(str(path), image)
    return fname


def _decode_upload(contents: bytes) -> np.ndarray:
    """Decode uploaded bytes to OpenCV image."""
    arr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image")
    return img


async def _run_detection(
    image: np.ndarray,
    latitude: Optional[float],
    longitude: Optional[float],
    altitude: Optional[float],
    confidence: Optional[float],
    uav_mode: bool = True,
) -> List[dict]:
    """Run pipeline with concurrency control (Semaphore)."""
    async with inference_semaphore:
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            partial(
                pipeline.process_image,
                image,
                latitude=latitude,
                longitude=longitude,
                altitude=altitude,
                confidence_threshold=confidence,
                uav_mode=uav_mode,
            ),
        )


# ── Endpoints ──────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "message": "Road Irregularity Detection API v2",
        "model": "YOLOv8n (3 classes: pothole, crack, manhole)",
        "status": "online",
        "dashboard": "/dashboard/index.html",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": pipeline.detector.model is not None,
        "demo_mode": pipeline.detector.demo_mode,
        "stored_results": store.count(),
    }


@app.post("/detect")
async def detect_image(
    file: UploadFile = File(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    altitude: Optional[float] = Form(None),
    confidence: Optional[float] = Form(None),
    uav_mode: bool = Form(True),
    model_mode: str = Form("speed"),
):
    """Detect road irregularities in an uploaded image."""
    t0 = time.time()
    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(400, "File must be an image")

        contents = await file.read()
        image = _decode_upload(contents)

        # Save original upload
        upload_name = _save_image(image, UPLOADS_DIR, prefix="up_")

        # Optional model switch (Phase 4)
        if model_mode and model_mode in ["speed", "accuracy"]:
             pipeline.detector.switch_mode(model_mode)

        # Run detection (async — non-blocking)
        results = await _run_detection(image, latitude, longitude, altitude, confidence, uav_mode)

        # Generate and save annotated image (will use last loaded model)
        annotated = pipeline.detector.draw_detections(image.copy(), results)
        ann_name = _save_image(annotated, ANNOTATED_DIR, prefix="ann_")

        elapsed = round((time.time() - t0) * 1000, 1)

        # Persist to JSON storage
        entry = {
            "filename": file.filename,
            "upload_image": upload_name,
            "annotated_image": ann_name,
            "timestamp": datetime.now().isoformat(),
            "processing_ms": elapsed,
            "confidence_threshold": confidence or CONFIDENCE_THRESHOLD,
            "altitude": altitude,
            "detections": results,
            "summary": pipeline.get_summary(results),
        }
        rid = store.save(entry)

        log.info("Detected %d objects in %.1f ms (id=%s)", len(results), elapsed, rid)

        return JSONResponse(content={
            "success": True,
            "result_id": rid,
            "processing_ms": elapsed,
            "upload_image": f"/uploads/{upload_name}",
            "annotated_image": f"/annotated/{ann_name}",
            "detections": results,
            "summary": entry["summary"],
        })

    except HTTPException:
        raise
    except Exception as e:
        log.exception("Detection failed")
        raise HTTPException(500, str(e))


@app.post("/batch")
async def batch_detect(
    files: List[UploadFile] = File(...),
    latitude: Optional[float] = Form(None),
    longitude: Optional[float] = Form(None),
    altitude: Optional[float] = Form(None),
    confidence: Optional[float] = Form(None),
    uav_mode: bool = Form(True),
    model_mode: str = Form("speed"),
):
    """Batch upload and detect multiple images."""
    t0 = time.time()
    results_all = []
    for f in files:
        try:
            contents = await f.read()
            image = _decode_upload(contents)
            upload_name = _save_image(image, UPLOADS_DIR, prefix="up_")
            
            # Phase 4 & 6: dynamic switching
            if model_mode in ["speed", "accuracy"]:
                pipeline.detector.switch_mode(model_mode)
                
            dets = await _run_detection(image, latitude, longitude, altitude, confidence, uav_mode)
            annotated = pipeline.detector.draw_detections(image.copy(), dets)
            ann_name = _save_image(annotated, ANNOTATED_DIR, prefix="ann_")

            entry = {
                "filename": f.filename,
                "upload_image": upload_name,
                "annotated_image": ann_name,
                "timestamp": datetime.now().isoformat(),
                "altitude": altitude,
                "detections": dets,
                "summary": pipeline.get_summary(dets),
            }
            rid = store.save(entry)
            results_all.append({"result_id": rid, "filename": f.filename,
                                "detections": len(dets),
                                "annotated_image": f"/annotated/{ann_name}"})
        except Exception as e:
            results_all.append({"filename": f.filename, "error": str(e)})

    elapsed = round((time.time() - t0) * 1000, 1)
    total_dets = sum(r.get("detections", 0) for r in results_all)
    log.info("Batch: %d images, %d detections in %.1f ms", len(files), total_dets, elapsed)

    return {
        "success": True,
        "images_processed": len(files),
        "total_detections": total_dets,
        "processing_ms": elapsed,
        "results": results_all,
    }


@app.get("/results")
async def get_all_results(limit: int = Query(100, ge=1), offset: int = Query(0, ge=0)):
    data = store.get_all(limit, offset)
    return {"total": store.count(), "limit": limit, "offset": offset, "results": data}


@app.get("/results/{result_id}")
async def get_result_by_id(result_id: str):
    entry = store.get_by_id(result_id)
    if entry is None:
        raise HTTPException(404, "Result not found")
    return entry


@app.get("/report")
async def get_report(severity: Optional[str] = None, class_name: Optional[str] = None):
    all_dets = store.get_all_detections()
    filtered = store.query(severity=severity, class_name=class_name)
    summary = pipeline.get_summary(filtered)
    return {
        "total_results": store.count(),
        "total_detections": len(all_dets),
        "filtered_detections": len(filtered),
        "filters": {"severity": severity, "class": class_name},
        "summary": summary,
        "detections": filtered,
    }


@app.get("/stats")
async def get_statistics():
    all_dets = store.get_all_detections()
    if not all_dets:
        return {"total_images": 0, "total_detections": 0,
                "by_class": {}, "by_severity": {}, "average_confidence": 0}
    cls_c, sev_c, tot_conf = {}, {"low": 0, "medium": 0, "high": 0}, 0.0
    for d in all_dets:
        cls_c[d["class"]] = cls_c.get(d["class"], 0) + 1
        s = d.get("severity", "unknown")
        if s in sev_c:
            sev_c[s] += 1
        tot_conf += d["confidence"]
    return {
        "total_images": store.count(),
        "total_detections": len(all_dets),
        "by_class": cls_c,
        "by_severity": sev_c,
        "average_confidence": round(tot_conf / len(all_dets), 4),
    }


@app.get("/heatmap")
async def get_heatmap_data():
    """Return GPS + severity data for heatmap rendering."""
    all_dets = store.get_all_detections()
    points = []
    for d in all_dets:
        if "gps" in d:
            intensity = {"high": 1.0, "medium": 0.6, "low": 0.3}.get(d.get("severity", "low"), 0.3)
            points.append([d["gps"]["latitude"], d["gps"]["longitude"], intensity])
    return {"points": points, "count": len(points)}


@app.delete("/results")
async def clear_results():
    n = store.clear()
    return {"success": True, "message": f"Cleared {n} results"}


if __name__ == "__main__":
    import uvicorn
    log.info("Starting API server on http://%s:%d", API_HOST, API_PORT)
    uvicorn.run(app, host=API_HOST, port=API_PORT, log_level="info")
