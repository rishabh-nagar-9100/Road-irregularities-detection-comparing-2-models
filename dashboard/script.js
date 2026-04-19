// ═══════════════════════════════════════════════════════════
//  Road Defect Detection — Dashboard v2
//  - Confidence threshold slider
//  - Heatmap toggle
//  - Batch upload
//  - Fixed icon mapping (manhole)
//  - Annotated image display
// ═══════════════════════════════════════════════════════════

const API_URL = 'http://localhost:8000';

let map, heatLayer;
let markers = [];
let selectedFiles = [];
let currentImage = null;
let currentDetections = [];
let heatmapVisible = false;

const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadBtn = document.getElementById('uploadBtn');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');

// ==================== NOTIFICATIONS ====================
function showNotification(message, type = 'info') {
    const div = document.createElement('div');
    div.className = `alert alert-${type}`;
    Object.assign(div.style, {
        position: 'fixed', top: '20px', right: '20px',
        zIndex: '9999', maxWidth: '400px',
    });
    const icons = { success: 'check-circle', error: 'exclamation-circle',
                    warning: 'exclamation-triangle', info: 'info-circle' };
    div.innerHTML = `
        <span class="alert-icon"><i class="fas fa-${icons[type] || 'info-circle'}"></i></span>
        <div>
            <strong>${type.charAt(0).toUpperCase() + type.slice(1)}</strong>
            <p style="margin:4px 0 0;font-size:13px;">${message}</p>
        </div>`;
    document.body.appendChild(div);
    setTimeout(() => { div.style.animation = 'slideIn 0.3s ease reverse'; setTimeout(() => div.remove(), 300); }, 4000);
}

// ==================== MAP ====================
function initMap() {
    const el = document.getElementById('map');
    if (!el) return;
    map = L.map('map').setView([28.6139, 77.2090], 13);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap', maxZoom: 19,
    }).addTo(map);

    // Heatmap layer (lazy-loaded)
    if (typeof L.heatLayer === 'function') {
        heatLayer = L.heatLayer([], { radius: 25, blur: 15, maxZoom: 17 });
    }
}

// ==================== FILE HANDLING ====================
uploadArea.addEventListener('dragover', e => { e.preventDefault(); uploadArea.classList.add('dragover'); });
uploadArea.addEventListener('dragleave', () => uploadArea.classList.remove('dragover'));
uploadArea.addEventListener('drop', e => {
    e.preventDefault(); uploadArea.classList.remove('dragover');
    if (e.dataTransfer.files.length > 0) handleFileSelect(e.dataTransfer.files[0]);
});
uploadArea.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', e => { if (e.target.files.length > 0) handleFiles(e.target.files); });

function handleFiles(files) {
    selectedFiles = Array.from(files).filter(f => f.type.startsWith('image/'));
    if (selectedFiles.length === 0) { showNotification('Select image files only', 'error'); return; }
    
    if (selectedFiles.length === 1) {
        handleSingleFile(selectedFiles[0]);
    } else {
        selectedFiles = selectedFiles.slice(0, 10); // Limit to 10 for batch demo
        showNotification(`Batch mode: ${selectedFiles.length} files loaded`, 'success');
        uploadArea.innerHTML = `
            <div style="text-align:center">
                <div class="upload-icon" style="color:var(--primary)"><i class="fas fa-layer-group"></i></div>
                <div class="upload-text">Batch Mode: ${selectedFiles.length} files</div>
                <div class="upload-hint">Ready for batch analysis</div>
            </div>`;
        document.getElementById('actionSection').style.display = 'block';
    }
}

function handleSingleFile(file) {
    if (file.size > 10 * 1024 * 1024) { showNotification('Max 10 MB per image', 'error'); return; }
    showNotification(`Loaded: ${file.name}`, 'success');
    const reader = new FileReader();
    reader.onload = e => {
        const img = new Image();
        img.onload = () => { currentImage = img; displayImage(img); document.getElementById('actionSection').style.display = 'block'; };
        img.src = e.target.result;
    };
    reader.readAsDataURL(file);
    uploadArea.innerHTML = `
        <div style="text-align:center">
            <div class="upload-icon" style="color:var(--success)"><div class="fas fa-check-circle"></div></div>
            <div class="upload-text">✓ ${file.name}</div>
            <div class="upload-hint">${(file.size/1024/1024).toFixed(2)} MB • Ready</div>
        </div>`;
}

function clearImage() {
    selectedFiles = []; currentImage = null; currentDetections = [];
    canvas.style.display = 'none';
    document.getElementById('previewContainer').style.display = 'none';
    document.getElementById('noPreview').style.display = 'block';
    document.getElementById('actionSection').style.display = 'none';
    const annEl = document.getElementById('annotatedSection');
    if (annEl) annEl.style.display = 'none';
    uploadArea.innerHTML = `
        <span class="upload-icon"><i class="fas fa-images"></i></span>
        <div class="upload-text">Drag images or a folder</div>
        <div class="upload-hint">or click to browse detections (Supports Batch)</div>
        <input type="file" id="fileInput" accept="image/*" multiple>`;
    // Re-attach since innerHTML replaced the element
    const newInput = document.getElementById('fileInput');
    uploadArea.addEventListener('click', () => newInput.click());
    newInput.addEventListener('change', e => { if (e.target.files.length > 0) handleFiles(e.target.files); });
    showNotification('Cleared', 'info');
}

// ==================== IMAGE DISPLAY ====================
function displayImage(img, detections = null) {
    document.getElementById('previewContainer').style.display = 'block';
    document.getElementById('noPreview').style.display = 'none';
    canvas.width = img.width; canvas.height = img.height;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0);
    if (detections && detections.length > 0) drawDetectionsOnCanvas(detections);
    document.getElementById('imageInfo').textContent = `${img.width} × ${img.height}px`;
}

function drawDetectionsOnCanvas(detections) {
    detections.forEach(det => {
        const { x1, y1, width, height } = det.bbox;
        const color = det.severity === 'high' ? '#ef4444' : det.severity === 'medium' ? '#f59e0b' : '#10b981';
        ctx.strokeStyle = color; ctx.lineWidth = 2;
        ctx.strokeRect(x1, y1, width, height);
        const label = `${det.class} ${(det.confidence * 100).toFixed(0)}%`;
        ctx.font = 'bold 12px sans-serif';
        const tw = ctx.measureText(label).width + 8;
        ctx.fillStyle = color; ctx.fillRect(x1, y1 - 20, tw, 18);
        ctx.fillStyle = 'white'; ctx.fillText(label, x1 + 4, y1 - 6);
    });
}

// ==================== DETECTION ====================
async function uploadImage() {
    if (selectedFiles.length === 0) { showNotification('Select images first', 'warning'); return; }
    
    if (selectedFiles.length > 1) {
        return await uploadBatch();
    }

    const formData = new FormData();
    formData.append('file', selectedFiles[0]);
    formData.append('latitude', '28.6139');
    formData.append('longitude', '77.2090');

    // Confidence threshold from slider
    const slider = document.getElementById('confSlider');
    if (slider) formData.append('confidence', (slider.value / 100).toString());

    // Drone / Research Mode (Phase 3 & 4)
    const uavToggle = document.getElementById('uavToggle');
    formData.append('uav_mode', uavToggle ? uavToggle.checked : true);
    
    const modelMode = document.getElementById('modelMode');
    formData.append('model_mode', modelMode ? modelMode.value : 'speed');

    // Altitude
    const altInput = document.getElementById('altitudeInput');
    if (altInput && altInput.value) formData.append('altitude', altInput.value);

    const btn = document.getElementById('uploadBtn');
    btn.disabled = true; btn.innerHTML = '<div class="spinner"></div> Analyzing...';
    try {
        const t0 = Date.now();
        const res = await fetch(`${API_URL}/detect`, { method: 'POST', body: formData });
        if (!res.ok) throw new Error(`API ${res.status}`);
        const result = await res.json();
        const elapsed = Date.now() - t0;
        currentDetections = result.detections || [];
        // Always redraw the image to ensure previous detections are cleared from the canvas
        if (currentImage) displayImage(currentImage, currentDetections);

        // Show annotated image
        if (result.annotated_image) {
            const annEl = document.getElementById('annotatedSection');
            const annImg = document.getElementById('annotatedImg');
            if (annEl && annImg) {
                annImg.src = `${API_URL}${result.annotated_image}`;
                annEl.style.display = 'block';
            }
        }

        updateDetections(currentDetections);
        updateStatistics(currentDetections, result.processing_ms || elapsed);
        updateMap(currentDetections);
        showNotification(currentDetections.length > 0
            ? `${currentDetections.length} defect(s) detected`
            : 'No defects — road looks good', 'success');
    } catch (err) {
        console.error(err);
        showNotification('Detection failed. Is the API running at localhost:8000?', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-play"></i> <span>Analyze Image</span>';
    }
}

async function uploadBatch() {
    const formData = new FormData();
    selectedFiles.forEach(f => formData.append('files', f));
    formData.append('latitude', '28.6139');
    formData.append('longitude', '77.2090');
    
    const slider = document.getElementById('confSlider');
    if (slider) formData.append('confidence', (slider.value / 100).toString());
    
    formData.append('uav_mode', document.getElementById('uavToggle').checked);
    formData.append('model_mode', document.getElementById('modelMode').value);

    const altInput = document.getElementById('altitudeInput');
    if (altInput && altInput.value) formData.append('altitude', altInput.value);

    const btn = document.getElementById('uploadBtn');
    btn.disabled = true; btn.innerHTML = '<div class="spinner"></div> Analyzing Batch...';
    
    try {
        const res = await fetch(`${API_URL}/batch`, { method: 'POST', body: formData });
        if (!res.ok) throw new Error(`API ${res.status}`);
        const result = await res.json();
        
        showNotification(`Batch complete: ${result.images_processed} files processed`, 'success');
        
        // In batch mode, we pull the consolidated report data
        const reportRes = await fetch(`${API_URL}/report`);
        const report = await reportRes.json();
        
        currentDetections = report.detections || [];
        updateDetections(currentDetections);
        updateStatistics(currentDetections, result.processing_ms);
        updateMap(currentDetections);
        
        // Show batch summary table (Phase 6)
        const batchSection = document.getElementById('batchSection');
        const tableBody = document.getElementById('batchTableBody');
        if (batchSection && tableBody) {
            batchSection.style.display = 'block';
            tableBody.innerHTML = result.results.map(r => `
                <tr style="border-bottom:1px solid var(--border)">
                    <td style="padding:12px 8px;">${r.filename}</td>
                    <td style="padding:12px 8px;"><strong>${r.detections}</strong> objects</td>
                    <td style="padding:12px 8px;">
                        <span class="severity-badge ${r.detections > 0 ? 'severity-medium' : 'severity-low'}">
                            ${r.detections > 0 ? 'DEFECTS' : 'CLEAR'}
                        </span>
                    </td>
                    <td style="padding:12px 8px;">
                        <button class="btn-secondary" style="padding:4px 8px; font-size:11px" onclick="viewBatchResult('${r.result_id}')">
                            VIEW
                        </button>
                    </td>
                </tr>
            `).join('');
        }
        
    } catch (err) {
        console.error(err);
        showNotification('Batch upload failed', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-play"></i> <span>Analyze Images</span>';
    }
}

// ==================== DETECTIONS LIST ====================
function updateDetections(detections) {
    const list = document.getElementById('detectionsList');
    const none = document.getElementById('noDetections');
    if (!detections.length) { list.style.display = 'none'; none.style.display = 'block'; return; }
    none.style.display = 'none'; list.style.display = 'block';
    const icons = {
        'pothole': 'fa-road-circle-exclamation',
        'crack': 'fa-road-barrier',
        'manhole': 'fa-circle-dot',
    };
    list.innerHTML = detections.map((d, i) => `
        <div class="detection-item" onclick="highlightDetection(${i})">
            <div class="detection-header">
                <div class="detection-class">
                    <i class="fas ${icons[d.class] || 'fa-map-marker'}"></i> ${d.class}
                </div>
                <span class="severity-badge severity-${d.severity}">${d.severity.toUpperCase()}</span>
            </div>
            <div class="detection-confidence">
                Confidence: <strong>${(d.confidence * 100).toFixed(1)}%</strong>
                ${d.severity_score ? `| Score: <strong>${(d.severity_score * 100).toFixed(0)}</strong>` : ''}
            </div>
            <div class="detection-coords">
                ${d.gps ? `${d.gps.latitude.toFixed(4)}°, ${d.gps.longitude.toFixed(4)}°` : ''}
            </div>
        </div>`).join('');
}

// ==================== STATISTICS ====================
function updateStatistics(detections, processingTime = 0) {
    document.getElementById('detectionCount').textContent = detections.length;
    
    // Per-class counters
    const counts = { pothole: 0, crack: 0, manhole: 0 };
    // Confidence buckets
    let high = 0, med = 0, low = 0;

    if (detections.length > 0) {
        const avg = (detections.reduce((s, d) => s + d.confidence, 0) / detections.length * 100).toFixed(1);
        document.getElementById('avgConfidence').textContent = avg + '%';
        
        detections.forEach(d => {
            // Count classes
            if (counts.hasOwnProperty(d.class)) counts[d.class]++;
            
            // Bucket confidence
            if (d.confidence >= 0.7) high++;
            else if (d.confidence >= 0.4) med++;
            else low++;
        });

        const sevs = detections.map(d => d.severity);
        document.getElementById('avgSeverity').textContent =
            sevs.includes('high') ? 'HIGH' : sevs.includes('medium') ? 'MEDIUM' : 'LOW';
    } else {
        document.getElementById('avgConfidence').textContent = '0%';
        document.getElementById('avgSeverity').textContent = 'NONE';
    }

    // Update UI Elements (Phase 5)
    Object.keys(counts).forEach(cls => {
        const el = document.getElementById(`count-${cls}`);
        if (el) el.textContent = counts[cls];
    });

    const total = detections.length || 1;
    const updateBar = (id, val) => {
        const el = document.getElementById(id);
        if (el) el.style.width = ((val / total) * 100).toFixed(0) + '%';
    };
    
    updateBar('bar-high', detections.length ? high : 0);
    updateBar('bar-med', detections.length ? med : 0);
    updateBar('bar-low', detections.length ? low : 0);

    if (processingTime > 0) document.getElementById('processingTime').textContent = processingTime + 'ms';
}

// ==================== MAP ====================
function updateMap(detections) {
    markers.forEach(m => { if (map.hasLayer(m)) map.removeLayer(m); });
    markers = [];
    if (!map || !detections.length) return;

    const heatPoints = [];
    detections.forEach(det => {
        const { latitude, longitude } = det.gps;
        const colors = { high: '#ef4444', medium: '#f59e0b', low: '#10b981' };
        const color = colors[det.severity] || '#0066cc';
        const marker = L.circleMarker([latitude, longitude], {
            radius: 8, fillColor: color, color: 'white', weight: 2, opacity: 1, fillOpacity: 0.9,
        }).bindPopup(`
            <strong>${det.class}</strong><br/>
            Severity: <span style="color:${color};font-weight:bold">${det.severity.toUpperCase()}</span><br/>
            Confidence: ${(det.confidence * 100).toFixed(1)}%<br/>
            Area: ${det.bbox.area.toFixed(0)}px²
            ${det.severity_score ? `<br/>Score: ${(det.severity_score * 100).toFixed(0)}` : ''}
        `).addTo(map);
        markers.push(marker);
        const intensity = { high: 1.0, medium: 0.6, low: 0.3 }[det.severity] || 0.3;
        heatPoints.push([latitude, longitude, intensity]);
    });

    if (markers.length > 0) map.fitBounds(L.featureGroup(markers).getBounds().pad(0.1));

    // Update heatmap layer data
    if (heatLayer) {
        heatLayer.setLatLngs(heatPoints);
        if (heatmapVisible) heatLayer.addTo(map);
    }
}

function toggleHeatmap() {
    if (!heatLayer) { showNotification('Heatmap plugin not loaded', 'warning'); return; }
    heatmapVisible = !heatmapVisible;
    if (heatmapVisible) { heatLayer.addTo(map); showNotification('Heatmap ON', 'info'); }
    else { map.removeLayer(heatLayer); showNotification('Heatmap OFF', 'info'); }
    const btn = document.getElementById('heatmapBtn');
    if (btn) btn.textContent = heatmapVisible ? '🔥 Hide Heatmap' : '🔥 Show Heatmap';
}

function highlightDetection(index) {
    if (markers[index] && map) { markers[index].openPopup(); map.panTo(markers[index].getLatLng()); }
}

// ==================== DOWNLOAD ====================
function downloadResults() {
    if (!currentDetections.length) { showNotification('No detections', 'warning'); return; }
    const report = { timestamp: new Date().toISOString(), totalDetections: currentDetections.length, detections: currentDetections };
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `detection_report_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
    showNotification('Report downloaded', 'success');
}

// ==================== SLIDER ====================
function updateSliderLabel(val) {
    const label = document.getElementById('confValue');
    if (label) label.textContent = val + '%';
}

function toggleUavMode(checked) {
    const status = document.getElementById('uavStatus');
    if (status) {
        status.textContent = checked ? 'Enabled' : 'Disabled';
        status.style.color = checked ? 'var(--primary)' : '#6b7280';
    }
    showNotification(`UAV Mode (SAHI+CLAHE) ${checked ? 'ON' : 'OFF'}`, 'info');
}

function updateModelMode(mode) {
    showNotification(`Inference focus: ${mode === 'accuracy' ? 'YOLOv5 Accuracy' : 'YOLOv8 Speed'}`, 'info');
}

async function viewBatchResult(id) {
    try {
        const res = await fetch(`${API_URL}/results/${id}`);
        const data = await res.json();
        
        currentDetections = data.detections || [];
        
        // Load original image to canvas
        const img = new Image();
        img.onload = () => {
            currentImage = img;
            displayImage(img, currentDetections);
        };
        img.src = `${API_URL}/uploads/${data.upload_image}`;
        
        // Show annotated
        const annImg = document.getElementById('annotatedImg');
        const annSection = document.getElementById('annotatedSection');
        if (annImg) {
            annImg.src = `${API_URL}/annotated/${data.annotated_image}`;
            annSection.style.display = 'block';
        }
        
        updateDetections(currentDetections);
        updateMap(currentDetections);
        showNotification(`Viewing details for ${data.filename}`, 'info');
        
    } catch (err) {
        showNotification('Failed to load result' + err, 'error');
    }
}

// ==================== INIT ====================
document.addEventListener('DOMContentLoaded', () => { initMap(); });
window.addEventListener('resize', () => { if (map) map.invalidateSize(); });
