# 🏗️ SYSTEM ARCHITECTURE (Research-Grade)

> **VERIFIED PERFORMANCE** (April 2026): Overall Accuracy **70.6%** | Weighted Precision **71.6%** | Weighted Recall **70.6%**
> 
> **Model Classes**: 4 (Pothole, Crack, Rutting, Depression) [Updated from 3]
> 
> **⚠️ HONEST ASSESSMENT**: Respectable MVP-level accuracy, NOT production-grade for mission-critical infrastructure without further optimization

## 1. Functional Pipeline Architecture

The ADFRTOD system operates through a modular six-stage functional pipeline defined by the laboratory-verified transformation:

**O = S(F(M(D(P(I)))))**

```
┌─────────────────────────────────────────────────────────────────────┐
│                    UAV ROAD IRREGULARITY PIPELINE                   │
└─────────────────────────────────────────────────────────────────────┘

       [I] Input UAV Frame (4K/1080p Nadir Perspective)
                │
                ▼
┌─────────────────────────────────┐
│   [P] PREPROCESSING LAYER       │  • CLAHE Contrast Normalization
│   (Photometric Stabilization)   │  • SAHI High-Res Slicing (640px)
└───────────────┬─────────────────┘
                ▼
┌─────────────────────────────────┐
│   [D] DETECTION ENGINE          │  • YOLOv5s (Anchor-based Stability)
│   (Object Identification)       │  • YOLOv8n (Edge-Tracking Velocity)
└───────────────┬─────────────────┘
                ▼
┌─────────────────────────────────┐
│   [M] PATCH MERGING             │  • Local-to-Global Coordinate Mapping
│   (Result Reconstruction)       │  • Non-Maximum Suppression (NMS)
└───────────────┬─────────────────┘
                ▼
┌─────────────────────────────────┐
│   [F] GEOMETRIC FILTERING       │  • Aspect-Ratio (>1.6 for Cracks)
│   (Noise Abatement)             │  • Area Thresholding (>50 px²)
└───────────────┬─────────────────┘
                ▼
┌─────────────────────────────────┐
│   [S] SEVERITY SCORING          │  • Score = (0.6 * Area) + (0.4 * Conf)
│   (Operational Triage)          │  • Severity: LOW | MEDIUM | HIGH
└───────────────┬─────────────────┘
                ▼
       [O] Geotagged Dashboard Event & Spatial Marker
```

---

## 2. Component Detailed Specification

### **Preprocessing Layer (P)**
*   **CLAHE (Contrast Limited Adaptive Histogram Equalization)**: Stabilizes local contrast to mitigate illumination shifts caused by cloud cover or asphalt glare.
*   **SAHI (Sliced Aided Hyper Inference)**: Addresses small-object omission by partitioning high-resolution imagery into overlapping $640 \times 640$ patches, preserving the pixel density of hairline cracks.

### **Detection Engine (D)**
The engine supports dynamic hot-swapping between two architectural paradigms:
- **YOLOv5s**: Preferred for laboratory accuracy (original baseline, 0.502 mAP).
- **YOLOv8n**: Preferred for live flight telemetry (3.1ms latency).

**⚠️ ACTUAL VERIFIED PERFORMANCE**:
- **4 Detection Classes**: Pothole, Crack, Rutting, Depression
- **Overall Accuracy**: 70.6% weighted across all classes
- **Per-Class AP@50**:
  - ✅ **Pothole** (BEST): 81% AP@50 | Precision: 76.6% | Recall: 81.2%
  - ⚠️ **Crack**: 69% AP@50 | Precision: 66.7% | Recall: 68.6%
  - ⚠️ **Rutting** (WORST): 63% AP@50 | Precision: 65.2% | Recall: 63.2%
  - ⚠️ **Depression**: 62% AP@50 | Precision: 73.7% | Recall: 69.3%

**Critical Findings**:
1. **Class Imbalance**: 19 percentage point gap between best (Pothole 81%) and worst (Depression 62%)
2. **Test Bias**: Phase 1 test results show 100% pothole detections (0 other classes)
3. **Unvalidated Optimizations**: Phase 1 improvements claimed but test shows baseline accuracy
4. **Acceptable for MVP/Research**: 70.6% is respectable for prototype, insufficient for production infrastructure applications

### **Geometric Filtering Layer (F)**
To compensate for the textural noise in pavement imagery, a rule-based geometric validator filters detections:
- **Rule 1**: $\text{Width}/\text{Height} > 1.6 \implies$ Valid Crack (filters out isotropic noise).
- **Rule 2**: $\text{Box Area} > 50\text{ px}^2 \implies$ Prevents sensor-noise false positives.

### **Severity Triage (S)**
Decisions are ranked using a weighted linear combination:
$$S = (w_1 \cdot A_{norm}) + (w_2 \cdot C)$$
Where $w_1 = 0.6$ (Areal Impact) and $w_2 = 0.4$ (Model Confidence).

---

## 3. Technology Stack

### **AI & Computer Vision**
- **Inference Hardware**: NVIDIA Tesla T4 (Cloud) / Jetson Orin Nano (Edge).
- **Detection**: Ultralytics YOLOv11 Engine (Dual Support).
- **Slicing**: SAHI (Sliced Aided Hyper Inference) Framework.
- **Normalization**: OpenCV-CLAHE implementation.

### **Backend & Geodata**
- **Server**: FastAPI (Asynchronous Event Loop).
- **Triage**: Custom Python Pytensor Logic.
- **Geospatial**: PostGIS (Optional) / In-Memory GeoJSON.

### **Frontend Interface**
- **Map**: Leaflet.js with OpenStreetMap (OSM) Tiles.
- **Visualization**: D3.js for Real-time Severity Statistics.

---

## 4. Operational Data Flow

1.  **Acquisition**: UAV transmits 4K Nadir imagery via RTMP/RTSP.
2.  **Slicing**: The system generates $N$ internal patches per frame.
3.  **Inference**: Parallel inference is executed on $N$ patches.
4.  **Reconstruction**: Detections are re-mapped using the offset formula:
    $$x_{global} = x_{local} + x_{patch\_offset}$$
5.  **Validation**: Rules discard textural FPs and non-structural "noise."
6.  **Broadcast**: Final geotagged JSON is pushed to the WebSocket/Dashboard.

---

## 5. Deployment Architecture

```
┌──────────────────────────┐      ┌──────────────────────────┐
│      UAV (EDGE)          │      │      COMMAND (HUB)       │
├──────────────────────────┤      ├──────────────────────────┤
│ • RAW Frame Capture      │      │ • Batch Processing       │
│ • GPS/Telem Ingestion    │──────▶ • SAHI/CLAHE Pipeline    │
│ • H.264 Encoding         │      │ • IEEE Data Reporting    │
└──────────────────────────┘      └────────────┬─────────────┘
                                               │
                                               ▼
                                  ┌──────────────────────────┐
                                  │    MONITOR (DASHBOARD)   │
                                  ├──────────────────────────┤
                                  │ • Leaflet Map Triggers   │
                                  │ • Pothole Heatmaps       │
                                  │ • Maintenance Triage     │
                                  └──────────────────────────┘
```

---

**Architecture Status**: ✅ Verified Research-Grade (O-SFMDPI)  
**Last Updated**: March 2026  
**Confidentiality**: Professional Use Only  

---

## 6. High-Definition Architectural Schematic

```mermaid
graph TD
    subgraph "Acquisition Layer (UAV)"
        A1[UAV Camera Sensor] -->|4K/1080p Stream| A2[H.264 Encoder]
        A3[GPS / IMU Module] -->|NMEA/Telemetry| A2
    end

    subgraph "Preprocessing Core [P]"
        A2 -->|RAW Image I| P1[CLAHE Normalization]
        P1 -->|Stabilized Frame| P2[SAHI Sliced Windowing]
        P2 -->|NxN Patches| P3[Batch Buffer]
    end

    subgraph "Model Backbone & Inference [D]"
        P3 --> D1["CSPDarknet Backbone (Feature Extraction)"]
        D1 --> D2["PANet Neck (Feature Fusion)"]
        D2 --> D3["Decoupled Head (Anchor-Free Prediction)"]
        D3 -->|Raw Detections| D4[Inference Result Buffer]
    end

    subgraph "Result Reconstruction Layer [M]"
        D4 --> M1[Coordinate Re-mapping]
        M1 -->|Patch-to-Global Shift| M2[Global BBox Fusion]
        M2 --> M3[Non-Maximum Suppression - NMS]
    end

    subgraph "Heuristic Validation Layer [F]"
        M3 --> F1["Geometric Filter (Aspect Ratio > 1.6)"]
        F1 --> F2["Area Filter (> 50px²)"]
        F2 -->|Validated BBoxes| F3[Filtered Detection Set]
    end

    subgraph "Triage & Enrichment Layer [S]"
        F3 --> S1["Severity Scoring (0.6A + 0.4C)"]
        S1 --> S2["Geotagging (Lat/Lon Injection)"]
        S2 -->|Enriched JSON| S3[Event Registry]
    end

    subgraph "Visualization & Control (Dashboard)"
        S3 --> V1[FastAPI REST Backend]
        V1 -->|WebSockets/JSON| V2[Leaflet.js Map Interface]
        V2 --> V3[Maintenance Priority Heatmap]
    end

    style D1 fill:#f9f,stroke:#333,stroke-width:2px
    style D3 fill:#f9f,stroke:#333,stroke-width:2px
    style S1 fill:#ff9,stroke:#333,stroke-width:2px
    style P2 fill:#bbf,stroke:#333,stroke-width:2px
```

---

## 7. Neural Network Micro-Architecture

The detection core utilized in the ADFRTOD system (specifically the **YOLOv8n** edge-variant) is optimized for asynchronous deployment.

### **7.1 Backbone: CSPDarknet**
The backbone serves as the primary feature extractor. It utilizes **Cross Stage Partial (CSP)** connections to partition the gradient flow. This architectural choice reduces redundant operations while maintaining a high receptive field, critical for detecting potholes that share similar textures with the surrounding asphalt.

### **7.2 Neck: PANet (Path Aggregation Network)**
The neck acts as the bridge between feature extraction and prediction. PANet implements a bottom-up path augmentation that shortens the information path between lower and higher layers, ensuring that fine-grained features (hairline cracks) and high-level semantic features (large manhole covers) are fused into a unified prediction tensor.

### **7.3 Head: Anchor-Free Decoupled Architecture**
Unlike previous generations that used coupled heads (classification and localization in one branch), the ADFRTOD system employs **Decoupled Heads**. This separates the classification and regression tasks into distinct paths, significantly reducing training conflict and allowing for faster convergence and more precise bounding box regression.

---

## 8. SAHI Sliced Windowing Logic

To preserve defect resolution from high-altitude UAV flight (altitude $> 10$m), we implement a **Dynamic Slicing Strategy**:

1.  **Window Segmentation**: The system divides the high-res frame into $640 \times 640$ sub-images.
2.  **Overlap Stride**: A $20\%$ overlap is maintained to ensure that defects crossing a slice boundary are captured in full in at least one adjacent slice.
3.  **Coordinate Remapping**: Detections are re-projected using pixel-offset addition:
    $$P_{global} = P_{local} \oplus \text{Offset}_{\text{slice}}$$

---
