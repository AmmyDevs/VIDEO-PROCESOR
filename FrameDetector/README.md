# G4 Detector

**Group 4 — Object Detection & Tracking Application**

A browser-based video processing application that detects and tracks objects in real-time using YOLOv8n and ByteTrack. Built as part of the Speech, Audio and Video Processing course assignment.

---

## What This App Does

G4 Detector accepts a video file (or webcam feed), processes each frame through a YOLOv8n neural network for object detection, and assigns persistent tracking IDs to each detected object across frames using ByteTrack. The annotated video — with bounding boxes, class labels, confidence scores, and track IDs — streams back to the browser in real-time.

**Example:** A car driving through a scene gets detected as "car" with confidence 0.89 and assigned track ID #1. When the same car appears 10 frames later, it still has track ID #1. A new person entering the scene gets track ID #2.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.9+, FastAPI, Uvicorn |
| Detection | YOLOv8n (Ultralytics), COCO 80 classes |
| Tracking | ByteTrack (Kalman-based, built into Ultralytics) |
| Video Processing | OpenCV, NumPy |
| Frontend | React 18, TypeScript, Vite |
| Styling | Tailwind CSS 3.4 |
| State Management | Zustand 5 |
| Icons | Lucide React |
| Package Manager | Bun |

---

## Project Structure

```
model-b/
├── backend/                      # Python FastAPI server
│   ├── main.py                   # App entry — endpoints, WebSocket, session management
│   ├── detector.py               # YOLOv8n + ByteTrack wrapper
│   ├── utils.py                  # Frame annotation, JPEG encoding
│   ├── requirements.txt          # Python dependencies
│   ├── yolov8n.pt                # Model weights (auto-downloaded on first run)
│   ├── venv/                     # Python virtual environment
│   └── tests/
│       ├── test_detector.py      # 6 tests — model loading, detection
│       ├── test_tracker.py       # 4 tests — track ID persistence
│       ├── test_api.py           # 7 tests — REST endpoints
│       └── test_websocket.py     # 6 tests — WebSocket protocol
│
├── frontend/                     # React + Vite application
│   ├── public/
│   │   ├── favicon.svg           # Browser tab icon (G4 mark)
│   │   └── icon.svg              # App icon
│   ├── src/
│   │   ├── main.tsx              # React entry point
│   │   ├── App.tsx               # Root component — view routing
│   │   ├── types.ts              # TypeScript type definitions
│   │   ├── store.ts              # Zustand state store
│   │   ├── services/
│   │   │   ├── api.ts            # REST calls (upload, video URL)
│   │   │   └── ws.ts             # WebSocket client class
│   │   ├── components/
│   │   │   ├── Header.tsx        # Logo + connection status badge
│   │   │   ├── Footer.tsx        # App footer
│   │   │   ├── UploadView.tsx    # Upload state container
│   │   │   ├── UploadZone.tsx    # Drag-and-drop file upload
│   │   │   ├── SampleVideos.tsx  # Quick-select sample video buttons
│   │   │   ├── DetectionWorkspace.tsx  # Detection state container
│   │   │   ├── CanvasPanel.tsx   # Canvas receiving JPEG frames
│   │   │   ├── ControlsPanel.tsx # Sliders + Start/Stop/Reset
│   │   │   ├── StatsPanel.tsx    # FPS, objects, tracks count
│   │   │   ├── TrackList.tsx     # Scrollable track list
│   │   │   ├── TrackItem.tsx     # Single track row
│   │   │   └── ui/               # Reusable primitives
│   │   │       ├── Button.tsx
│   │   │       ├── Slider.tsx
│   │   │       ├── Badge.tsx
│   │   │       └── Select.tsx
│   │   └── lib/
│   │       ├── constants.ts      # COCO classes, colors, defaults
│   │       └── utils.ts          # cn(), getTrackColor(), formatTime()
│   ├── index.html                # Vite HTML entry
│   ├── package.json              # Dependencies + scripts
│   ├── vite.config.ts            # Dev server + proxy to :8000
│   ├── tailwind.config.ts        # Sahara theme tokens
│   ├── postcss.config.js         # Tailwind + autoprefixer
│   ├── tsconfig.json             # TypeScript config
│   └── docs/                     # Project documentation
│       ├── 01-backend-handoff.md
│       ├── 02-page-design.md
│       ├── 03-architecture.md
│       └── 04-app-structure.md
│
├── sample_videos/                # Test video clips
│   ├── car.mp4
│   ├── butterfly.mp4
│   ├── fire.mp4
│   └── greenfly.mp4
│
├── Assignment.md                 # Original assignment specification
└── README.md                     # This file
```

---

## Prerequisites

| Requirement | Version | Check Command |
|---|---|---|
| Python | 3.9+ | `python3 --version` |
| Node.js | 18+ | `node --version` |
| Bun | 1.0+ | `bun --version` |
| ffmpeg (optional) | any | `ffmpeg -version` |

---

## Quick Start

### 1. Clone and Enter the Project

```bash
cd model-b
```

### 2. Set Up the Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

On first run, Ultralytics automatically downloads `yolov8n.pt` (~6MB).

Backend is now running at:
- API: http://localhost:8000
- Swagger docs: http://localhost:8000/docs

### 3. Set Up the Frontend

Open a **second terminal**:

```bash
cd frontend

# Install dependencies
bun install

# Start dev server
bun run dev
```

Frontend is now running at: http://localhost:5173

### 4. Use the App

1. Open http://localhost:5173 in your browser
2. Drag and drop a video file (or click to browse)
3. Adjust detection settings (confidence, frame skip, resolution)
4. Click **Start** to begin detection + tracking
5. Click **Stop** to pause, **Reset** to upload a different video

---

## Running Backend Tests

```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v --tb=short
```

Expected output:

```
tests/test_detector.py::test_model_loads PASSED
tests/test_detector.py::test_detect_returns_results PASSED
tests/test_detector.py::test_detection_structure PASSED
tests/test_detector.py::test_detect_car_video PASSED
tests/test_detector.py::test_detect_empty_frame PASSED
tests/test_detector.py::test_confidence_threshold PASSED
tests/test_tracker.py::test_track_ids_assigned PASSED
tests/test_tracker.py::test_ids_persist_across_frames PASSED
tests/test_tracker.py::test_new_object_gets_new_id PASSED
tests/test_tracker.py::test_ids_are_integers PASSED
tests/test_api.py::test_root_serves_html PASSED
tests/test_api.py::test_docs_endpoint PASSED
tests/test_api.py::test_upload_video PASSED
tests/test_api.py::test_upload_no_file PASSED
tests/test_api.py::test_upload_invalid_format PASSED
tests/test_api.py::test_get_video PASSED
tests/test_api.py::test_get_video_missing PASSED
tests/test_websocket.py::test_ws_connects PASSED
tests/test_websocket.py::test_ws_invalid_session PASSED
tests/test_websocket.py::test_ws_start_command PASSED
tests/test_websocket.py::test_ws_receives_binary_frame PASSED
tests/test_websocket.py::test_ws_receives_metadata PASSED
tests/test_websocket.py::test_ws_stop_command PASSED
======================== 23 passed in 34.55s =========================
```

---

## How It Works

### Detection Pipeline

```
Video File
  → Frame Extraction (OpenCV)
    → YOLOv8n Inference (Ultralytics)
      → ByteTrack ID Assignment
        → Annotation (bounding boxes + labels + IDs)
          → JPEG Encoding
            → WebSocket Stream to Browser
              → Canvas Rendering
```

### Communication Protocol

| Method | Endpoint | Purpose |
|---|---|---|
| HTTP POST | `/upload` | Upload video, get session ID |
| HTTP GET | `/video/{id}` | Serve uploaded video for playback |
| WebSocket | `/ws/{id}` | Real-time frame streaming |

**WebSocket message flow:**

```
Client → Server:  {"action": "start", "config": {"confidence": 0.4, "frame_skip": 1, "resolution": 416}}
Server → Client:  [binary JPEG frame]
Server → Client:  {"type": "frame_metadata", "fps": 8.5, "objects_detected": 3, "tracks": [...]}
                  (repeats per frame)
Client → Server:  {"action": "stop"}
```

### What Gets Detected

YOLOv8n is pretrained on **COCO 80 classes** including: person, car, dog, cat, chair, bottle, phone, bicycle, motorcycle, bus, truck, bird, horse, and 66 more. No custom training required.

---

## Configuration

### Detection Settings

| Setting | Range | Default | Description |
|---|---|---|---|
| Confidence | 0.1–1.0 | 0.4 | Minimum confidence threshold for detections |
| Frame Skip | 1–10 | 1 | Process every Nth frame (higher = faster, less smooth) |
| Resolution | 320, 416, 512, 640 | 416 | Input resolution for YOLO (square, pixels) |

### Hardware Considerations

| Hardware | Recommended Settings |
|---|---|
| 8GB RAM, CPU-only (target) | Resolution: 416, Frame Skip: 1–2, Confidence: 0.4 |
| 16GB RAM, CPU | Resolution: 512, Frame Skip: 1, Confidence: 0.3 |
| GPU available | Resolution: 640, Frame Skip: 1, Confidence: 0.25 |

---

## Supported Video Formats

| Format | Extension | Status |
|---|---|---|
| MPEG-4 | .mp4 | Supported |
| AVI | .avi | Supported |
| QuickTime | .mov | Supported |
| Matroska | .mkv | Supported |
| WebM | .webm | Supported |

Maximum file size: **500MB**

---

## Deployment

### Production Build

```bash
# Build frontend
cd frontend
bun run build
# Output: frontend/dist/

# Backend serves dist/ as static files
cd ../backend
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

The backend serves the built frontend from `dist/` — single server, single port, no CORS.

### Run Script

```bash
chmod +x run.sh
./run.sh
```

---

## Architecture Decisions

| Decision | Rationale |
|---|---|
| **FastAPI over Flask/Django** | Native WebSocket support, async-native, auto-docs at /docs |
| **YOLOv8n over larger models** | Smallest YOLO variant, 6MB weights, runs on CPU at 8+ FPS |
| **ByteTrack over DeepSORT** | No re-ID CNN needed (lighter on 8GB RAM), integrated with Ultralytics |
| **React + Vite over Next.js** | Single-page tool, no SSR/routing needed, static output served by FastAPI |
| **Zustand over Redux** | Minimal boilerplate, single store, no provider wrapping |
| **Native fetch over Axios** | Only 2 REST endpoints, zero bundle cost |
| **Tailwind over CSS-in-JS** | No runtime overhead, utility-first, no class name conflicts |
| **Backend-sent annotations** | Pre-annotated JPEG frames — frontend just draws images, no box calculation |

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `No space left on device` | Clean `/tmp/model_b_uploads/`: `rm -rf /tmp/model_b_uploads/*` |
| WebSocket won't connect | Ensure backend is running on port 8000 |
| Slow frame rate | Increase `frame_skip` or `confidence` threshold |
| No detections | Lower confidence to 0.2, ensure video has visible objects |
| `ModuleNotFoundError` | Activate venv: `source backend/venv/bin/activate` |
| Frontend can't reach backend | Check both servers running, Vite proxy configured |

---

## API Reference

Full API documentation is available at http://localhost:8000/docs (Swagger UI) when the backend is running.

---

## Authors

**Group 4** — Speech, Audio and Video Processing

---

## License

Academic use only. This project was built for course coursework.
