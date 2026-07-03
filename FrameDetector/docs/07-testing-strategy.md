# 07 — Testing Strategy

## Goal

Verify the backend is fully operational **before any frontend integration**. Each layer is tested independently.

## Layer 1: Unit Tests (no server)

### test_detector.py

| Test | What It Verifies |
|---|---|
| `test_model_loads` | YOLOv8n loads without error |
| `test_detect_returns_results` | `detect_and_track()` returns a list of detections |
| `test_detection_structure` | Each detection has `bbox`, `label`, `confidence`, `track_id` |
| `test_detect_car_video` | First frame of car.mp4 returns ≥1 car detection |
| `test_detect_empty_frame` | Black frame returns empty detection list |
| `test_confidence_threshold` | Detections below threshold are filtered out |

```bash
cd backend && python -m pytest tests/test_detector.py -v
```

### test_tracker.py

| Test | What It Verifies |
|---|---|
| `test_track_ids_assigned` | Each detection has a non-null track_id |
| `test_ids_persist_across_frames` | Same object in consecutive frames keeps same track_id |
| `test_new_object_gets_new_id` | Object entering frame gets a new unique ID |
| `test_ids_are_integers` | All track_id values are integers |

```bash
cd backend && python -m pytest tests/test_tracker.py -v
```

## Layer 2: API Endpoint Tests (FastAPI TestClient)

### test_api.py

| Test | What It Verifies |
|---|---|
| `test_upload_video` | POST /upload returns 200 + session_id |
| `test_upload_no_file` | POST /upload without file returns 400 |
| `test_upload_invalid_format` | POST /upload with .txt returns 400 |
| `test_get_video` | GET /video/{id} returns video file |
| `test_get_video_missing` | GET /video/{id} for nonexistent id returns 404 |
| `test_root_serves_html` | GET / returns HTML page |
| `test_docs_endpoint` | GET /docs returns Swagger UI |

```bash
cd backend && python -m pytest tests/test_api.py -v
```

## Layer 3: WebSocket Integration Test

### test_websocket.py

| Test | What It Verifies |
|---|---|
| `test_ws_connects` | WebSocket connection to /ws/{id} succeeds |
| `test_ws_start_command` | Sending {"action":"start"} begins frame streaming |
| `test_ws_receives_binary_frame` | Server sends binary JPEG data |
| `test_ws_receives_metadata` | Server sends JSON with fps, tracks, object_count |
| `test_ws_stop_command` | Sending {"action":"stop"} stops streaming |
| `test_ws_invalid_session` | Connecting with bad session_id returns error |

```bash
cd backend && python -m pytest tests/test_websocket.py -v
```

## Layer 4: Performance Benchmark

```bash
cd backend && source venv/bin/activate
python -c "
from detector import detect_and_track
import cv2, time

cap = cv2.VideoCapture('../sample_videos/car.mp4')
frames = []
while cap.isOpened():
    ret, f = cap.read()
    if not ret: break
    frames.append(f)
cap.release()

start = time.time()
for f in frames:
    detect_and_track(f, conf=0.4)
elapsed = time.time() - start
print(f'Processed {len(frames)} frames in {elapsed:.1f}s')
print(f'Average FPS: {len(frames)/elapsed:.1f}')
"
```

**Target:** ≥5 FPS at 416px on HP EliteBook 820 G4.

## Layer 5: Manual Verification Checklist

- [ ] `GET /docs` shows Swagger UI
- [ ] Upload car.mp4 → session_id returned
- [ ] WebSocket connects, frames stream with bounding boxes
- [ ] Track IDs visible on annotated frames
- [ ] IDs persist when same car appears across frames
- [ ] Stop command halts streaming
- [ ] Upload butterfly.mp4 → bird detected with track ID
- [ ] CPU usage stays reasonable (<80% sustained)

## Running All Tests

```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v --tb=short
```

Expected output:
```
tests/test_detector.py    PASSED
tests/test_tracker.py     PASSED
tests/test_api.py         PASSED
tests/test_websocket.py   PASSED
======================== 15 passed in X.XXs ========================
```
