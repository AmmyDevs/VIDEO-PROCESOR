# 05 — Codebase Structure

```
model-b/
├── docs/                          # Project documentation
│   ├── 01-requirements.md         # What we're building, constraints, success criteria
│   ├── 02-tech-stack.md           # Every tool chosen, why, alternatives rejected
│   ├── 03-architecture.md         # System architecture with Mermaid diagrams
│   ├── 04-api-contract.md         # REST endpoints + WebSocket protocol
│   ├── 05-codebase-structure.md   # This file
│   ├── 06-development.md          # Dev setup, run commands, testing loops
│   └── 07-testing-strategy.md     # How we verify backend works
│
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   │                              #   - POST /upload (save video, return session_id)
│   │                              #   - GET /video/{id} (serve uploaded video)
│   │                              #   - WS /ws/{id} (detection + tracking loop)
│   │                              #   - GET / (serve frontend)
│   │                              #   - Static file serving
│   │
│   ├── detector.py                # YOLOv8n + ByteTrack
│   │                              #   - load_model(): load YOLOv8n once
│   │                              #   - detect_and_track(frame, conf): run inference + tracking
│   │                              #   - Returns: list of {bbox, label, confidence, track_id}
│   │
│   ├── utils.py                   # Frame processing helpers
│   │                              #   - preprocess(frame, target_size): resize + normalize
│   │                              #   - draw_detections(frame, detections): draw boxes + labels + IDs
│   │                              #   - encode_jpeg(frame, quality): compress frame for WebSocket
│   │
│   ├── requirements.txt           # Python dependencies
│   │                              #   fastapi, uvicorn, websockets, ultralytics,
│   │                              #   opencv-python, numpy, python-multipart
│   │
│   ├── tests/                     # Backend test suite
│   │   ├── test_detector.py       # Unit tests: model loads, detects objects, handles edge cases
│   │   ├── test_tracker.py        # Unit tests: track IDs persist across frames
│   │   ├── test_api.py            # Endpoint tests: upload, video serve, error handling
│   │   └── test_websocket.py      # Integration tests: WS connection, frame streaming
│   │
│   └── models/
│       └── yolov8n.pt             # Pretrained weights (auto-downloaded by ultralytics)
│
├── frontend/                      # Vite project
│   ├── index.html                 # Main page: upload + video display + controls
│   ├── package.json               # Vite + TypeScript deps
│   ├── vite.config.ts             # Vite config (proxy to backend in dev)
│   ├── tsconfig.json
│   ├── src/
│   │   ├── main.ts                # Entry point: init WebSocket, bind controls
│   │   ├── ws.ts                  # WebSocket client: connect, send config, receive frames
│   │   ├── canvas.ts              # Canvas renderer: draw frames + overlay track info
│   │   └── controls.ts            # UI controls: upload, start/stop, confidence slider
│   └── public/
│       └── favicon.ico
│
├── sample_videos/                 # Test clips for demo
│   ├── butterfly.mp4
│   ├── car.mp4
│   ├── fire.mp4
│   └── greenfly.mp4
│
├── README.md                      # Setup + run instructions
└── run.sh                         # Start script: backend + frontend
```

## Data Flow Between Modules

```
main.py
  ├── receives HTTP upload → saves file
  ├── receives WS connection → spawns async task
  │     ├── calls detector.detect_and_track(frame)
  │     │     ├── uses ultralytics YOLO model
  │     │     └── returns detections with track_ids
  │     ├── calls utils.draw_detections(frame, detections)
  │     │     └── returns annotated frame
  │     ├── calls utils.encode_jpeg(annotated_frame)
  │     │     └── returns compressed bytes
  │     └── sends bytes + metadata over WebSocket
  └── serves static files (frontend)
```

## Module Responsibilities

| Module | Responsibility | Depends On |
|---|---|---|
| `main.py` | HTTP routing, WebSocket lifecycle, session management | detector, utils |
| `detector.py` | Model loading, inference, tracking | ultralytics, numpy |
| `utils.py` | Frame preprocessing, annotation drawing, JPEG encoding | cv2, numpy |
| `frontend/src/ws.ts` | WebSocket connection, message parsing | browser WebSocket API |
| `frontend/src/canvas.ts` | Render frames on HTML Canvas | Canvas API |
| `frontend/src/controls.ts` | Upload form, sliders, start/stop buttons | DOM API |
