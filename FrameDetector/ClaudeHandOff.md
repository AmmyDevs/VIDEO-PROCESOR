# ClaudeHandOff.md — Model B Operational Technical Reference

> **Purpose:** Complete technical handoff document for Model B (Object Detection + Tracking). Covers every library, algorithm, processing pipeline, file, API, script, configuration, and known challenge. No UI implementation details — purely operational.

---

## 1. System Identity

| Property | Value |
|---|---|
| Application | G4 Detector — Model B |
| Purpose | Real-time object detection + persistent tracking in video |
| Architecture | Client-server (browser frontend ↔ FastAPI backend) |
| Detection Model | YOLOv8n (nano) pretrained on COCO 80 classes |
| Tracking Algorithm | ByteTrack (Kalman-filter-based, via Ultralytics) |
| Target Hardware | HP EliteBook 820 G4, 8GB RAM, CPU-only, Ubuntu |
| Performance Target | ≥5 FPS at 416px resolution on target hardware |

---

## 2. Library Stack with Exact Versions

### 2.1 Backend (Python)

| Library | Version | Role | Import Path |
|---|---|---|---|
| Python | 3.13.7 | Runtime | `python3` |
| FastAPI | 0.115.6 | HTTP + WebSocket framework | `fastapi` |
| Uvicorn | 0.34.0 | ASGI server | `uvicorn` |
| Websockets | 14.2 | WebSocket protocol implementation | `websockets` |
| Ultralytics | 8.4.85 | YOLOv8n model loading + inference + tracking | `ultralytics.YOLO` |
| OpenCV | 5.0.0 | Frame capture, resize, color conversion, annotation drawing, JPEG encoding | `cv2` |
| NumPy | 2.4.4 | Array operations underpinning OpenCV frames | `numpy` |
| Python-multipart | 0.0.20 | Multipart form data parsing for file upload | `python_multipart` |
| PyTorch | 2.12.1+cpu | Backend inference engine for YOLOv8n (CPU-only build) | `torch` |
| Torchvision | 0.27.1+cpu | Image transforms (dependency of Ultralytics) | `torchvision` |
| httpx | 0.28.1 | HTTP client for FastAPI TestClient (test dependency) | `httpx` |
| pytest | 9.1.1 | Test framework | `pytest` |

### 2.2 Frontend (TypeScript)

| Library | Version | Role |
|---|---|---|
| React | 18.3.1 | UI rendering framework |
| ReactDOM | 18.3.1 | DOM renderer |
| TypeScript | 5.6.3 | Type-safe JavaScript |
| Vite | 6.4.3 | Build tool + dev server + HMR |
| Zustand | 5.0.14 | State management (single store) |
| Tailwind CSS | 3.4.19 | Utility-first CSS framework |
| Lucide React | 0.468.0 | Icon library |
| clsx | 2.1.1 | Conditional class names |
| tailwind-merge | 2.6.1 | Tailwind class deduplication |
| @vitejs/plugin-react | 4.7.0 | Vite React plugin (JSX transform) |
| PostCSS | 8.5.16 | CSS processing (Tailwind pipeline) |
| Autoprefixer | 10.5.2 | CSS vendor prefixing |

### 2.3 System Dependencies

| Dependency | Purpose | Required? |
|---|---|---|
| ffmpeg | Wider video codec support (MKV, WebM) | Optional |
| Bun | JavaScript package manager + runtime | Required for frontend |
| Node.js 18+ | Vite dev server runtime | Required for frontend |

---

## 3. File Inventory — Every Operational File

### 3.1 Backend Files

| File | Lines | Purpose |
|---|---|---|
| `backend/main.py` | 179 | FastAPI app: POST /upload, GET /video/{id}, WS /ws/{id}, GET /, CORS, session management, WebSocket detection loop |
| `backend/detector.py` | 46 | YOLOv8n model loading (lazy singleton), `detect_and_track()` — runs inference + ByteTrack, returns detection list |
| `backend/utils.py` | 49 | `draw_detections()` — OpenCV annotation, `encode_jpeg()` — JPEG compression, `preprocess()` — resize + pad, `get_color()` — track ID → color |
| `backend/requirements.txt` | 9 | Python dependency pinning |
| `backend/yolov8n.pt` | ~6MB | Pretrained YOLOv8n weights (auto-downloaded by Ultralytics on first run) |
| `backend/venv/` | — | Python virtual environment |

### 3.2 Backend Test Files

| File | Lines | Tests | What It Validates |
|---|---|---|---|
| `backend/tests/__init__.py` | 0 | — | Package marker |
| `backend/tests/test_detector.py` | 74 | 6 | Model loads, detection returns list, detection structure (bbox/label/confidence/track_id), car detection ≥1, empty frame returns [], high conf ≤ low conf |
| `backend/tests/test_tracker.py` | 71 | 4 | track_id assigned, IDs persist across consecutive frames, new objects get new IDs, all track_ids are integers |
| `backend/tests/test_api.py` | 62 | 7 | Root serves HTML, /docs returns Swagger, upload returns 200+session_id, upload without file returns 422, upload .txt returns 400, GET /video/{id} returns video, GET /video/missing returns 404 |
| `backend/tests/test_websocket.py` | 97 | 6 | WS connects, invalid session returns error JSON, start command triggers streaming, binary frame received (JPEG magic bytes), metadata JSON received, stop command accepted |

### 3.3 Frontend Files

| File | Lines | Purpose |
|---|---|---|
| `frontend/index.html` | 12 | Vite HTML entry, loads /src/main.tsx |
| `frontend/package.json` | 38 | Dependencies + scripts (dev, build, lint, format) |
| `frontend/vite.config.ts` | 30 | Dev server :5173, strictPort, proxy /upload /video /docs /ws to :8000 |
| `frontend/tailwind.config.ts` | 25 | Sahara color tokens, Inter + JetBrains Mono fonts |
| `frontend/postcss.config.js` | 6 | Tailwind + autoprefixer plugins |
| `frontend/tsconfig.json` | 22 | Strict TypeScript, react-jsx, bundler resolution |
| `frontend/tsconfig.node.json` | 15 | Node types for config files |
| `frontend/src/main.tsx` | 11 | React entry — renders `<App />` into #root |
| `frontend/src/App.tsx` | 22 | Root — switches between UploadView and DetectionWorkspace based on store status |
| `frontend/src/index.css` | 14 | Tailwind directives + Google Fonts import + base styles |
| `frontend/src/types.ts` | 34 | Track, DetectionConfig, UploadResponse, FrameMetadata, ConnectionStatus |
| `frontend/src/store.ts` | 48 | Zustand store — sessionId, status, config, fps, objectCount, tracks, actions |
| `frontend/src/services/api.ts` | 18 | `uploadVideo()` — POST /upload with FormData, `getVideoUrl()` — builds video URL |
| `frontend/src/services/ws.ts` | 96 | `DetectionSocket` class — connect, start, stop, disconnect, onFrame/onMetadata/onError/onStatus callbacks |
| `frontend/src/lib/constants.ts` | 25 | COCO 80 class names, track color palette, default config, allowed formats, max file size |
| `frontend/src/lib/utils.ts` | 19 | `cn()` — clsx+twMerge, `getTrackColor()` — ID→color, `formatTime()` — seconds→MM:SS |
| `frontend/src/components/Header.tsx` | 41 | Logo + connection status badge |
| `frontend/src/components/Footer.tsx` | 7 | App footer |
| `frontend/src/components/UploadView.tsx` | 52 | Upload state container — calls api.uploadVideo, transitions to detection |
| `frontend/src/components/UploadZone.tsx` | 93 | Drag-and-drop + file input, validates format + size |
| `frontend/src/components/SampleVideos.tsx` | 37 | Fetches sample videos from /sample_videos/, creates File objects |
| `frontend/src/components/DetectionWorkspace.tsx` | 18 | Detection state container — CanvasPanel + Sidebar |
| `frontend/src/components/CanvasPanel.tsx` | 90 | Connects DetectionSocket, receives JPEG blobs, draws on `<canvas>` via Image+ObjectURL |
| `frontend/src/components/ControlsPanel.tsx` | 97 | Confidence/FrameSkip sliders, Resolution select, Start/Stop/Reset buttons |
| `frontend/src/components/StatsPanel.tsx` | 73 | FPS counter (color-coded), object count, track count, elapsed time |
| `frontend/src/components/TrackList.tsx` | 22 | Scrollable list of TrackItem components |
| `frontend/src/components/TrackItem.tsx` | 31 | Single track row — colored dot, ID, class, confidence bar |
| `frontend/src/components/ui/Button.tsx` | 36 | Button with variant (primary/secondary/danger/ghost) + size (sm/md/lg) |
| `frontend/src/components/ui/Slider.tsx` | 34 | Styled range input with label + value display |
| `frontend/src/components/ui/Badge.tsx` | 22 | Status badge (success/error/warning/neutral) |
| `frontend/src/components/ui/Select.tsx` | 27 | Styled select dropdown with label |

### 3.4 Documentation Files

| File | Purpose |
|---|---|
| `docs/01-requirements.md` | Project scope, constraints, success criteria |
| `docs/02-tech-stack.md` | Technology choices with alternatives considered |
| `docs/03-architecture.md` | System architecture with Mermaid diagrams |
| `docs/04-api-contract.md` | REST endpoints + WebSocket protocol specification |
| `docs/05-codebase-structure.md` | File tree + module responsibilities |
| `docs/06-development.md` | Dev setup, run commands, hot reload |
| `docs/07-testing-strategy.md` | 5-layer testing approach |
| `frontend/docs/01-backend-handoff.md` | API contract for frontend integration |
| `frontend/docs/02-page-design.md` | Visual design + Sahara theme |
| `frontend/docs/03-architecture.md` | Frontend architecture + data flow |
| `frontend/docs/04-app-structure.md` | Frontend file tree + conventions |
| `README.md` | Full project README |

### 3.5 Sample Data

| File | Size | Content |
|---|---|---|
| `sample_videos/car.mp4` | 131 MB | Cars on road — tests vehicle detection + multi-object tracking |
| `sample_videos/butterfly.mp4` | — | Bird/insect — tests small object detection |
| `sample_videos/fire.mp4` | — | Fire scene — tests non-rigid object detection |
| `sample_videos/greenfly.mp4` | — | Insects — tests small fast-moving object detection |

---

## 4. Algorithms and Processing Pipelines

### 4.1 YOLOv8n Detection Algorithm

**Architecture:** You Only Look Once v8, nano variant.

| Property | Value |
|---|---|
| Model | YOLOv8n (nano) |
| Parameters | ~3.2M |
| Input | RGB image, resized to 416×416 (configurable: 320, 416, 512, 640) |
| Output | Bounding boxes (xyxy format), class probabilities, confidence scores |
| Classes | 80 (COCO dataset) |
| Inference | Single forward pass through backbone → neck → head |
| NMS | Non-Maximum Suppression applied internally by Ultralytics |
| Pretrained | COCO 80 classes (person, car, dog, etc.) — no custom training |

**Inference call chain:**
```
model.track(frame, conf=0.4, persist=True, tracker="bytetrack.yaml", imgsz=416)
  → Ultralytics internal preprocessing (resize to 416×416, normalize to [0,1])
  → PyTorch forward pass (backbone → neck → detection head)
  → Output: Results object with boxes (xyxy, cls, conf, id)
```

### 4.2 ByteTrack Tracking Algorithm

**Algorithm:** Kalman-filter-based multi-object tracking with dual-stage association.

| Parameter | Value | Description |
|---|---|---|
| `tracker_type` | bytetrack | ByteTrack algorithm |
| `track_high_thresh` | 0.25 | First-stage match threshold (high-confidence detections) |
| `track_low_thresh` | 0.1 | Second-stage threshold (low-score recovery matches) |
| `new_track_thresh` | 0.25 | Threshold to initialize a new track |
| `track_buffer` | 30 | Frames to keep lost tracks alive before deletion |
| `match_thresh` | 0.8 | IoU/cost similarity threshold for association |
| `fuse_score` | True | Fuse detection score with motion/IoU for matching |

**How ByteTrack works per frame:**

1. **Detection stage:** YOLOv8n produces detections with confidence scores.
2. **First association (high confidence):** Detections with confidence ≥ `track_high_thresh` (0.25) are matched to existing tracks using IoU + Kalman predicted position. Hungarian algorithm solves the assignment.
3. **Second association (low confidence):** Unmatched detections with confidence ≥ `track_low_thresh` (0.1) are matched to unmatched tracks. This recovers objects that the detector is less sure about.
4. **Track initialization:** Detections that match no existing track (and exceed `new_track_thresh`) create new tracks.
5. **Track deletion:** Tracks not matched for `track_buffer` (30) frames are removed.
6. **Kalman update:** Matched tracks update their Kalman state (position + velocity). Unmatched tracks predict forward.

**Why ByteTrack over alternatives:**

| Alternative | Rejected Because |
|---|---|
| DeepSORT | Requires re-ID CNN — too heavy for 8GB RAM CPU-only |
| SORT | No low-confidence association — loses objects on occlusion |
| Centroid tracker | No motion prediction — loses ID on fast movement |

### 4.3 Frame Processing Pipeline (Per Frame)

```mermaid
flowchart TD
    A[cap.read - OpenCV] --> B{Frame available?}
    B -->|No| C[Loop back to frame 0]
    B -->|Yes| D{frame_number % frame_skip == 0?}
    D -->|No| E[Skip frame, increment counter]
    D -->|Yes| F[detect_and_track - detector.py]
    E --> A
    F --> G[YOLOv8n inference + ByteTrack]
    G --> H[Returns: bbox, label, confidence, track_id]
    H --> I[draw_detections - utils.py]
    I --> J[OpenCV rectangle + text annotation]
    J --> K[encode_jpeg - utils.py]
    K --> L[JPEG compression, quality=80]
    L --> M[WebSocket send_bytes - main.py]
    M --> N[WebSocket send_json - metadata]
    N --> A
```

### 4.4 Preprocessing Pipeline

The `preprocess()` function in `utils.py` (currently unused in the pipeline — Ultralytics handles its own preprocessing internally):

```
Input frame (any resolution)
  → Calculate scale = target_size / max(h, w)
  → Resize to (new_w, new_h) maintaining aspect ratio
  → Pad to (target_size, target_size) with gray (114)
  → Output: padded square frame + original dimensions
```

**Note:** This function exists but is not called in the detection pipeline. Ultralytics `model.track()` handles its own preprocessing (resize to `imgsz`, normalize). The function is available for custom preprocessing needs.

### 4.5 Annotation Pipeline

```
For each detection in frame:
  1. Extract bbox (x1, y1, x2, y2), label, confidence, track_id
  2. Get color from track_id → COLORS[track_id % 12]
  3. Draw rectangle: cv2.rectangle(annotated, (x1,y1), (x2,y2), color, thickness=2)
  4. Format tag: "#{track_id} {label} {confidence:.2f}"
  5. Calculate text size: cv2.getTextSize(tag, FONT_HERSHEY_SIMPLEX, 0.6, 1)
  6. Draw label background: filled rectangle above bbox
  7. Draw text: cv2.putText with white text on colored background
  → Output: annotated frame (copy of original with overlays)
```

### 4.6 JPEG Encoding

```
Input: annotated frame (numpy array, BGR)
  → cv2.imencode(".jpg", frame, [IMWRITE_JPEG_QUALITY, 80])
  → Output: binary JPEG bytes
  → Size: typically 50-200KB per frame (depends on scene complexity)
```

---

## 5. API Specification — Complete Contract

### 5.1 REST Endpoints

#### POST `/upload`

```
Request:
  Content-Type: multipart/form-data
  Body: file (video binary)

Response 200:
  {
    "session_id": "a1b2c3d4",    // 8-char hex UUID
    "filename": "car.mp4",
    "size_bytes": 137822083,
    "message": "Upload successful"
  }

Response 400:
  { "error": "Invalid format '.txt'. Allowed: {'.mp4', '.avi', '.mov', '.mkv', '.webm'}" }

Response 413:
  { "error": "File too large (max 500MB)" }

Response 422:
  // FastAPI validation error when no file provided

Internal behavior:
  1. Validate file extension against allowed set
  2. Generate session_id = uuid4().hex[:8]
  3. Save file to /tmp/model_b_uploads/{session_id}{ext}
  4. Store mapping: sessions[session_id] = Path
  5. Return JSON response
```

#### GET `/video/{session_id}`

```
Response 200:
  Content-Type: video/mp4
  Body: binary video file

Response 404:
  { "error": "Session not found" }

Internal behavior:
  1. Look up sessions[session_id]
  2. Verify file exists on disk
  3. Return FileResponse with media_type=video/mp4
```

#### GET `/`

```
Response 200:
  Content-Type: text/html
  Body: placeholder HTML page

// In production: serves Vite build output from dist/
```

#### GET `/docs`

```
Response 200:
  Swagger UI for API exploration
  // Auto-generated by FastAPI
```

### 5.2 WebSocket Protocol

#### Connection: `ws://localhost:8000/ws/{session_id}`

```
Connection lifecycle:
  1. Client connects
  2. Server accepts (websocket.accept())
  3. Server validates session_id exists in sessions dict
  4. If invalid: sends error JSON + closes
  5. If valid: opens cv2.VideoCapture on stored file path
  6. Server enters IDLE state (waiting for "start")
  7. Client sends "start" → server enters PROCESSING state
  8. Server streams frames until "stop" or disconnect
  9. Client sends "stop" → server stops processing
  10. Connection can be re-started (go back to step 7)
```

#### Client → Server Messages

**Start command:**
```json
{
  "action": "start",
  "config": {
    "confidence": 0.4,      // float, range 0.1-1.0
    "frame_skip": 1,        // int, range 1-10
    "resolution": 416       // int, values: 320|416|512|640
  }
}
```

**Stop command:**
```json
{ "action": "stop" }
```

#### Server → Client Messages

**Binary frame:** Raw JPEG bytes (no JSON wrapper)

**Frame metadata (sent after each binary frame):**
```json
{
  "type": "frame_metadata",
  "fps": 8.5,
  "objects_detected": 3,
  "tracks": [
    {
      "track_id": 1,
      "class": "car",
      "confidence": 0.89,
      "bbox": [1733, 1087, 2419, 1446]
    }
  ]
}
```

**Error:**
```json
{
  "type": "error",
  "message": "Session abc123 not found"
}
```

#### WebSocket State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle: WS connect, session valid
    Idle --> Idle: receive_text timeout (5s) → continue waiting
    Idle --> Processing: receive "start" command
    Idle --> Closed: receive "stop" or disconnect
    Processing --> Processing: frame processed → send binary + JSON
    Processing --> Processing: receive_text timeout (0.1s) → process next frame
    Processing --> Idle: receive "stop" command
    Processing --> Closed: WebSocketDisconnect or Exception
    Closed --> [*]: cap.release()
```

---

## 6. Data Structures

### 6.1 Backend Detection Dictionary

```python
{
    "bbox": (x1, y1, x2, y2),   # tuple[int, int, int, int] — xyxy format, original frame coords
    "label": "car",              # str — COCO class name
    "confidence": 0.89,          # float — 0.0 to 1.0
    "track_id": 1                # int — persistent ID from ByteTrack
}
```

### 6.2 Backend Session Map

```python
sessions: dict[str, Path] = {
    "a1b2c3d4": Path("/tmp/model_b_uploads/a1b2c3d4.mp4"),
    # ... grows as videos are uploaded
}
```

### 6.3 Frontend TypeScript Types

```typescript
interface Track {
  track_id: number;
  class: string;
  confidence: number;
  bbox: [number, number, number, number];  // [x1, y1, x2, y2]
}

interface DetectionConfig {
  confidence: number;   // 0.1–1.0
  frameSkip: number;    // 1–10
  resolution: number;   // 320|416|512|640
}

interface FrameMetadata {
  type: "frame_metadata";
  fps: number;
  objects_detected: number;
  tracks: Track[];
}

type ConnectionStatus = "idle" | "uploading" | "connected" | "detecting" | "disconnected" | "error";
```

### 6.4 Zustand Store Schema

```typescript
{
  sessionId: string | null;
  filename: string | null;
  status: ConnectionStatus;
  error: string | null;
  config: DetectionConfig;
  fps: number;
  objectCount: number;
  tracks: Track[];
  // Actions
  setSession(id, name): void;
  setStatus(status): void;
  setError(error): void;
  updateConfig(partial): void;
  updateFrameData(fps, objectCount, tracks): void;
  reset(): void;
}
```

---

## 7. Configuration Files

### 7.1 Vite Proxy Configuration

```typescript
// vite.config.ts
server: {
  port: 5173,
  strictPort: true,
  proxy: {
    "/upload":  { target: "http://localhost:8000", changeOrigin: true },
    "/video":   { target: "http://localhost:8000", changeOrigin: true },
    "/docs":    { target: "http://localhost:8000", changeOrigin: true },
    "/ws":      { target: "ws://localhost:8000", ws: true, rewriteWsOrigin: true },
  },
}
```

### 7.2 ByteTrack Tracker Configuration

```yaml
# bytetrack.yaml (shipped with Ultralytics 8.4.85)
tracker_type: bytetrack
track_high_thresh: 0.25
track_low_thresh: 0.1
new_track_thresh: 0.25
track_buffer: 30
match_thresh: 0.8
fuse_score: True
```

### 7.3 Backend CORS Configuration

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # All origins (development mode)
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 7.4 Upload Constraints

```python
ALLOWED_FORMATS = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB
UPLOAD_DIR = Path("/tmp/model_b_uploads")
SESSION_ID_LENGTH = 8  # hex characters from uuid4
```

---

## 8. Operational Scripts

### 8.1 Backend Start

```bash
cd model-b/backend
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

| Flag | Purpose |
|---|---|
| `--host 0.0.0.0` | Listen on all interfaces (not just localhost) |
| `--port 8000` | Fixed port for proxy configuration |
| `--reload` | Watch Python files, auto-restart on change (dev only) |

### 8.2 Frontend Start

```bash
cd model-b/frontend
bun install
bun run dev
```

| Script | Command | Purpose |
|---|---|---|
| `dev` | `vite` | Start dev server with HMR on :5173 |
| `build` | `tsc -b && vite build` | Type-check + produce dist/ for production |
| `preview` | `vite preview` | Preview production build locally |
| `lint` | `eslint . --ext .ts,.tsx` | Lint TypeScript files |
| `format` | `prettier --write "src/**/*.{ts,tsx}"` | Format code |

### 8.3 Run Both Together

```bash
# Terminal 1 — Backend
cd model-b/backend && source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 — Frontend
cd model-b/frontend
bun run dev
```

### 8.4 Test Commands

```bash
# Backend — full test suite
cd model-b/backend && source venv/bin/activate
python -m pytest tests/ -v --tb=short

# Backend — individual test layers
python -m pytest tests/test_detector.py -v    # Unit: detection
python -m pytest tests/test_tracker.py -v     # Unit: tracking
python -m pytest tests/test_api.py -v         # API endpoints
python -m pytest tests/test_websocket.py -v   # WebSocket integration

# Frontend — type check
cd model-b/frontend
npx tsc --noEmit

# Frontend — build
bun run build
```

### 8.5 Smoke Test (CLI)

```bash
# Upload
curl -F "file=@sample_videos/car.mp4" http://localhost:8000/upload

# Serve video
curl -o /dev/null -w "%{http_code}" http://localhost:8000/video/{session_id}

# WebSocket (Python)
python3 -c "
import asyncio, json, websockets
async def test():
    async with websockets.connect('ws://localhost:8000/ws/{session_id}') as ws:
        await ws.send(json.dumps({'action': 'start', 'config': {'confidence': 0.4, 'frame_skip': 1, 'resolution': 416}}))
        frame = await ws.recv()
        meta = json.loads(await ws.recv())
        print(f'fps={meta[\"fps\"]}, objects={meta[\"objects_detected\"]}, tracks={len(meta[\"tracks\"])}')
        await ws.send(json.dumps({'action': 'stop'}))
asyncio.run(test())
"
```

---

## 9. Performance Characteristics

### 9.1 Measured Performance

| Metric | Value | Conditions |
|---|---|---|
| Warm FPS | 2.1 | CPU-only, 416px, frame_skip=1, confidence=0.4 |
| Cold start FPS | 0.0 (first 2 frames) | Model loading + first inference |
| JPEG frame size | 50–200 KB | Depends on scene complexity |
| Upload throughput | ~30 MB/s | Local network, 131MB file |
| WebSocket latency | <50ms | Local proxy (Vite → FastAPI) |
| Model size | ~6 MB | yolov8n.pt weights |
| Venv size | ~1.5 GB | Full Python environment with PyTorch CPU |

### 9.2 FPS Calculation Algorithm

```python
# In main.py WebSocket handler:
fps_timer = time.time()
frame_number = 0

# After each processed frame:
now = time.time()
if now - fps_timer >= 1.0:
    fps = frame_number / (now - fps_timer + 0.001)
    fps_timer = now
    frame_number = 0
```

**Behavior:** FPS is calculated over 1-second windows. The counter resets every second. First window may show 0.0 FPS if fewer than 1 frame is processed in the first second.

### 9.3 Memory Usage

| Component | Estimated RAM |
|---|---|
| Python process (idle) | ~200 MB |
| YOLOv8n model loaded | ~50 MB |
| PyTorch CPU runtime | ~400 MB |
| OpenCV video capture | ~50 MB |
| Per-frame processing | ~30 MB (temporary) |
| **Total during detection** | **~730 MB** |

### 9.4 Performance Tuning Knobs

| Parameter | Effect on FPS | Effect on Quality |
|---|---|---|
| `resolution: 320` | Faster (~+30%) | Lower detection accuracy for small objects |
| `resolution: 416` | Baseline | Balanced (default) |
| `resolution: 640` | Slower (~-40%) | Best detection accuracy |
| `frame_skip: 2` | ~2x FPS | Half the temporal resolution |
| `frame_skip: 5` | ~5x FPS | Coarse temporal resolution |
| `confidence: 0.6` | Slightly faster (fewer objects) | Misses low-confidence detections |
| `confidence: 0.2` | Slightly slower (more objects) | More false positives |
| JPEG quality: 80 | Baseline | Good visual quality |
| JPEG quality: 50 | Smaller frames, faster transfer | Visible compression artifacts |

---

## 10. Known Challenges and Limitations

### 10.1 CPU-Only Inference Bottleneck

**Problem:** YOLOv8n inference on CPU is 5-10x slower than GPU. At 416px, the model processes ~2 frames/second on the target hardware (HP EliteBook 820 G4).

**Mitigation:** 
- Frame skip (process every Nth frame)
- Lower resolution (320px)
- Higher confidence threshold (fewer detections to annotate)

**Impact:** Real-time feel is degraded. For a 30 FPS video, only ~2 frames are processed per second.

### 10.2 WebSocket Proxy Instability

**Problem:** Vite's WebSocket proxy can throw ECONNRESET errors when the backend connection resets or when frames are sent faster than the proxy can buffer.

**Root cause:** The proxy sits between browser and FastAPI. Binary JPEG frames (50-200KB each) at high frequency can overwhelm the proxy buffer.

**Mitigation:**
- Backend uses 0.1s receive timeout (not tight polling)
- Backend catches broad exceptions to prevent crash on proxy disconnect
- Frontend connects once per session (no reconnection on status change)

**Impact:** Occasional frame drops during high-frequency streaming. Not critical — next frame replaces the dropped one.

### 10.3 Session State is In-Memory

**Problem:** The `sessions` dict is stored in Python memory. If the server restarts, all session mappings are lost. Uploaded files remain on disk but are orphaned.

**Mitigation:** 
- Files are in /tmp which auto-cleans
- For production: use database-backed session store

**Impact:** Server restart requires re-uploading videos.

### 10.4 Video Loop on End-of-File

**Problem:** When the video ends (`cap.read()` returns False), the handler loops back to frame 0 (`cap.set(cv2.CAP_PROP_POS_FRAMES, 0)`). This means the video plays forever.

**Design decision:** Intentional — allows continuous demo without re-uploading.

**Impact:** None for demo purposes. For production, would need explicit end-of-video handling.

### 10.5 Track ID Stability

**Problem:** ByteTrack assigns IDs based on IoU + Kalman prediction. Fast-moving objects or heavy occlusion can cause ID switches.

**ByteTrack parameters affecting stability:**
- `track_buffer: 30` — keeps lost tracks alive for 30 frames (1 second at 30 FPS)
- `match_thresh: 0.8` — high threshold means stricter matching (fewer false matches but more ID switches)
- `fuse_score: True` — fuses detection confidence with motion, stabilizes weak detections

**Impact:** Occasional ID switches on fast camera movement or heavy occlusion. Acceptable for demo.

### 10.6 No Webcam Support in Current Implementation

**Problem:** The backend only handles uploaded video files via `cv2.VideoCapture(file_path)`. Webcam capture (`cv2.VideoCapture(0)`) is not implemented.

**Scope decision:** Model B scope is file upload + detection + tracking. Webcam is out of scope per assignment requirements.

**Impact:** None — file upload is the required input mode.

### 10.7 Concurrent Session Limitation

**Problem:** Multiple simultaneous WebSocket sessions share the same Python process. Each session runs its own `detect_and_track()` loop. On CPU-only hardware, concurrent sessions will compete for CPU time and FPS will drop proportionally.

**Impact:** Designed for single-user demo. Not multi-tenant.

---

## 11. Deployment Architecture

```mermaid
flowchart LR
    subgraph Production
        A[Browser] -->|HTTP/WS| B[Uvicorn :8000]
        B --> C[FastAPI App]
        C --> D[YOLOv8n + ByteTrack]
        C --> E[OpenCV]
        B --> F[Static Files dist/]
    end
    
    subgraph Development
        G[Browser] -->|HTTP/WS :5173| H[Vite Dev Server]
        H -->|proxy| I[Uvicorn :8000]
        I --> J[FastAPI App]
        J --> K[YOLOv8n + ByteTrack]
        J --> L[OpenCV]
    end
```

### Production Deployment

```bash
# Build frontend
cd model-b/frontend && bun run build
# Output: dist/

# Backend serves dist/ + API on single port
cd model-b/backend && source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
# Single process, single port, no CORS needed
```

### Development Deployment

```bash
# Two processes, two ports, Vite proxies to backend
# Backend: :8000
# Frontend: :5173 (proxies /upload, /video, /ws to :8000)
```

---

## 12. COCO 80 Classes Reference

```
person, bicycle, car, motorcycle, airplane, bus, train, truck, boat,
traffic light, fire hydrant, stop sign, parking meter, bench, bird,
cat, dog, horse, sheep, cow, elephant, bear, zebra, giraffe, backpack,
umbrella, handbag, tie, suitcase, frisbee, skis, snowboard, sports ball,
kite, baseball bat, baseball glove, skateboard, surfboard, tennis racket,
bottle, wine glass, cup, fork, knife, spoon, bowl, banana, apple,
sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake, chair,
couch, potted plant, bed, dining table, toilet, tv, laptop, mouse,
remote, keyboard, cell phone, microwave, oven, toaster, sink,
refrigerator, book, clock, vase, scissors, teddy bear, hair drier,
toothbrush
```

---

## 13. Test Coverage Summary

| Layer | File | Tests | What It Validates |
|---|---|---|---|
| Unit: Detector | test_detector.py | 6 | Model loads, returns list, correct structure, car detected, empty frame, confidence filter |
| Unit: Tracker | test_tracker.py | 4 | IDs assigned, IDs persist, new objects get new IDs, IDs are integers |
| API | test_api.py | 7 | Root HTML, Swagger docs, upload success, upload rejection (no file, wrong format), video serve, video 404 |
| WebSocket | test_websocket.py | 6 | Connect, invalid session error, start command, binary frame (JPEG magic), metadata JSON, stop command |
| **Total** | **4 files** | **23** | **All backend functionality** |

### Test Execution

```bash
cd model-b/backend && source venv/bin/activate
python -m pytest tests/ -v --tb=short

# Expected: 23 passed in ~30s
```

---

## 14. Mermaid Architecture Diagrams

### 14.1 Complete System Architecture

```mermaid
graph TB
    subgraph Client["Browser"]
        A[React App]
        B[Zustand Store]
        C[WebSocket Client]
        D[Canvas Renderer]
        E[REST Client - fetch]
    end
    
    subgraph Server["FastAPI Backend"]
        F[POST /upload]
        G[GET /video/id]
        H[WS /ws/id]
        I[Session Manager]
        J[Frame Extractor - OpenCV]
        K[YOLOv8n Detector]
        L[ByteTrack Tracker]
        M[Annotation Drawer]
        N[JPEG Encoder]
    end
    
    subgraph Storage["Disk"]
        O[/tmp/model_b_uploads/]
        P[yolov8n.pt]
    end
    
    A --> B
    A --> E
    A --> C
    A --> D
    B --> C
    E -->|POST /upload| F
    E -->|GET /video/id| G
    C -->|WS connect| H
    F --> I
    G --> I
    H --> I
    I --> O
    H --> J
    J --> K
    K --> P
    K --> L
    L --> M
    M --> N
    N -->|binary JPEG| C
    N -->|JSON metadata| C
    C --> D
```

### 14.2 Detection + Tracking Pipeline

```mermaid
flowchart TD
    A[Video File on Disk] --> B[cv2.VideoCapture.read]
    B --> C{Frame available?}
    C -->|No| D[Loop to frame 0]
    C -->|Yes| E[Skip check: frame_number % frame_skip]
    D --> B
    E -->|Skip| F[Increment counter, next frame]
    E -->|Process| G[YOLOv8n model.track]
    F --> B
    G --> H[Internal: resize to 416x416]
    H --> I[Internal: normalize 0-1]
    I --> J[Internal: forward pass backbone→neck→head]
    J --> K[Internal: NMS filtering]
    K --> L[ByteTrack: first association - high confidence ≥0.25]
    L --> M[ByteTrack: second association - low confidence ≥0.1]
    M --> N[ByteTrack: new track initialization ≥0.25]
    N --> O[ByteTrack: Kalman predict + update]
    O --> P[Return: bbox + label + confidence + track_id]
    P --> Q[draw_detections - OpenCV annotation]
    Q --> R[encode_jpeg - JPEG compression]
    R --> S[WebSocket: send binary frame]
    R --> T[WebSocket: send JSON metadata]
    S --> U[Browser receives JPEG]
    T --> V[Browser receives metadata]
    U --> W[Draw on canvas]
    V --> X[Update stats + track list]
```

### 14.3 WebSocket Communication Flow

```mermaid
sequenceDiagram
    participant B as Browser
    participant V as Vite Proxy
    participant F as FastAPI
    participant O as OpenCV
    participant Y as YOLOv8n
    participant T as ByteTrack

    B->>V: WS connect /ws/{session_id}
    V->>F: Forward WS connection
    F->>F: Validate session_id
    F->>O: cv2.VideoCapture(path)
    F-->>B: Connection accepted
    
    Note over F: IDLE state — waiting for start
    
    B->>V: {"action":"start","config":{...}}
    V->>F: Forward message
    F->>F: Extract config (conf, frame_skip, resolution)
    F->>F: Set running=True
    
    loop Each frame
        F->>O: cap.read()
        O-->>F: raw frame (BGR numpy array)
        F->>Y: model.track(frame, conf, imgsz=416)
        Y->>T: Pass detections to ByteTrack
        T-->>Y: Assign track IDs
        Y-->>F: Results (boxes, classes, scores, ids)
        F->>F: draw_detections (OpenCV)
        F->>F: encode_jpeg (quality=80)
        F->>V: send_bytes(jpeg)
        V->>B: Forward binary frame
        F->>V: send_json(metadata)
        V->>B: Forward JSON metadata
    end
    
    B->>V: {"action":"stop"}
    V->>F: Forward message
    F->>F: Set running=False
    F->>O: cap.release()
    F-->>B: Connection closed
```

### 14.4 Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Uploading: User selects file
    Uploading --> Stored: POST /upload success
    Uploading --> Error: Upload failed (400/413/422)
    Stored --> Connected: WS connect success
    Stored --> Error: WS connect failed
    Connected --> Detecting: Send "start"
    Connected --> Idle: No activity (5s timeout)
    Detecting --> Connected: Send "stop"
    Detecting --> Disconnected: WS drops
    Connected --> Disconnected: WS drops
    Idle --> Detecting: Send "start"
    Idle --> Closed: Send "stop" or disconnect
    Disconnected --> Connected: Reconnect WS
    Closed --> [*]: Cleanup
```

---

## 15. Integration Checklist

- [x] Backend: FastAPI app with all endpoints operational
- [x] Backend: YOLOv8n loads and detects objects
- [x] Backend: ByteTrack assigns persistent IDs
- [x] Backend: WebSocket streams binary JPEG + JSON metadata
- [x] Backend: 23/23 tests pass
- [x] Frontend: Vite + React + TypeScript builds cleanly
- [x] Frontend: Zustand store manages all state
- [x] Frontend: WebSocket client receives frames + metadata
- [x] Frontend: Canvas renders annotated JPEG frames
- [x] Frontend: Controls send start/stop commands
- [x] Integration: Vite proxy routes to FastAPI
- [x] Integration: Upload → WebSocket → Detection → Render pipeline works end-to-end
- [x] Integration: Error handling for invalid sessions, formats, connections
