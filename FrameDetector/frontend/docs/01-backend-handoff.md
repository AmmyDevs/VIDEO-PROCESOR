# 01 — Backend Handoff

> The backend is **complete and tested** (23/23 tests pass). This document is the single source of truth for frontend integration. Do not modify backend code — build against this contract.

## Server

| Property | Value |
|---|---|
| URL | `http://localhost:8000` |
| Framework | FastAPI + Uvicorn |
| CORS | `allow_origins=["*"]` — all origins allowed in dev |
| Dev proxy | Vite proxies `/upload`, `/video`, `/ws` to `:8000` |

---

## REST Endpoints

### POST `/upload`

Upload a video file. Returns a session ID for WebSocket connection.

```
Content-Type: multipart/form-data
Body: file (video — .mp4, .avi, .mov, .mkv, .webm)
```

**Response 200:**
```json
{
  "session_id": "a1b2c3d4",
  "filename": "car.mp4",
  "size_bytes": 2048576,
  "message": "Upload successful"
}
```

**Response 400:** `{ "error": "Invalid format '.txt'. Allowed: {'.mp4', ...}" }`
**Response 413:** `{ "error": "File too large (max 500MB)" }`

**Frontend usage:**
```ts
const formData = new FormData();
formData.append("file", selectedFile);
const res = await fetch("/upload", { method: "POST", body: formData });
const { session_id } = await res.json();
```

---

### GET `/video/{session_id}`

Serves the uploaded video file for `<video>` element playback.

**Response 200:** Binary video stream (`Content-Type: video/mp4`)
**Response 404:** `{ "error": "Session not found" }`

**Frontend usage:**
```tsx
<video src={`/video/${sessionId}`} controls />
```

---

### GET `/`

Returns a placeholder HTML page. In production, FastAPI serves the Vite build output from `dist/` instead.

---

### GET `/docs`

Swagger UI for API exploration. Useful during development only.

---

## WebSocket Protocol

### Connection

```
ws://localhost:8000/ws/{session_id}
```

The `session_id` comes from the `/upload` response. Connection must happen **after** upload.

### Message Flow

```
Client                          Server
  |                               |
  |--- connect ------------------>|
  |<-- accept --------------------|
  |                               |
  |--- {"action":"start",  ------>|
  |     "config": {...}}          |
  |                               |
  |<-- [binary JPEG frame] -------|  (repeats per frame)
  |<-- {"type":"frame_metadata"}--|
  |                               |
  |--- {"action":"stop"} -------->|
  |<-- close ---------------------|
```

### Client → Server Messages

**Start detection:**
```json
{
  "action": "start",
  "config": {
    "confidence": 0.4,
    "frame_skip": 1,
    "resolution": 416
  }
}
```

| Field | Type | Default | Range | Description |
|---|---|---|---|---|
| `confidence` | number | 0.4 | 0.0–1.0 | Minimum detection confidence threshold |
| `frame_skip` | number | 1 | 1–10 | Process every Nth frame (higher = faster, less smooth) |
| `resolution` | number | 416 | 320–640 | Input resolution for YOLO (square, px) |

**Stop detection:**
```json
{ "action": "stop" }
```

### Server → Client Messages

**Binary frame:** Raw JPEG bytes. Sent first for each frame.

**Frame metadata:** JSON sent immediately after each binary frame.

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

| Field | Type | Description |
|---|---|---|
| `type` | string | Always `"frame_metadata"` |
| `fps` | number | Current processing frames per second |
| `objects_detected` | number | Count of objects in this frame |
| `tracks` | array | List of detected objects with tracking |
| `tracks[].track_id` | integer | Persistent ID (same object = same ID across frames) |
| `tracks[].class` | string | COCO class name (e.g. `"car"`, `"person"`, `"dog"`) |
| `tracks[].confidence` | number | 0.0–1.0 confidence score |
| `tracks[].bbox` | [x1, y1, x2, y2] | Bounding box in **original frame** coordinates (top-left x, top-left y, bottom-right x, bottom-right y) |

**Error:**
```json
{
  "type": "error",
  "message": "Video not found for session abc123"
}
```

### Important: Bbox Coordinate System

- `bbox` values are in the **original video resolution**, not the 416px processing resolution.
- To overlay on a canvas, you must scale: `canvasX = bbox * (canvasWidth / originalVideoWidth)`.
- The binary JPEG frame sent over WebSocket is already annotated (boxes drawn by backend). The `tracks` metadata is for the sidebar stats panel, not for re-drawing boxes on the frontend.

---

## COCO Classes (80 total)

The model detects these classes. Frontend may display them in stats/filters:

```
person, bicycle, car, motorcycle, airplane, bus, train, truck, boat, traffic light,
fire hydrant, stop sign, parking meter, bench, bird, cat, dog, horse, sheep, cow,
elephant, bear, zebra, giraffe, backpack, umbrella, handbag, tie, suitcase, frisbee,
skis, snowboard, sports ball, kite, baseball bat, baseball glove, skateboard,
surfboard, tennis racket, bottle, wine glass, cup, fork, knife, spoon, bowl, banana,
apple, sandwich, orange, broccoli, carrot, hot dog, pizza, donut, cake, chair, couch,
potted plant, bed, dining table, toilet, tv, laptop, mouse, remote, keyboard, cell phone,
microwave, oven, toaster, sink, refrigerator, book, clock, vase, scissors, teddy bear,
hair drier, toothbrush
```

---

## Session Lifecycle

1. User selects video file
2. Frontend sends `POST /upload` → receives `session_id`
3. Frontend opens `WS /ws/{session_id}`
4. Frontend sends `{"action": "start", "config": {...}}`
5. Server streams: `[binary JPEG] → [JSON metadata]` per frame
6. User clicks Stop → Frontend sends `{"action": "stop"}`
7. Server stops processing, closes WebSocket
8. User can start again with same session (reconnect WS, send start)

---

## Error Handling Checklist

| Scenario | Backend Behavior | Frontend Action |
|---|---|---|
| Upload invalid file type | 400 + error JSON | Show error toast, stay on upload |
| Upload too large | 413 + error JSON | Show "File too large" message |
| WS connect with bad session | Error JSON + close | Redirect to upload, show error |
| WS connection drops | Server closes cleanly | Auto-reconnect or show "Disconnected" |
| Video not found | 404 + error JSON | Remove session, show upload |
| No detections in frame | Empty `tracks: []` | Show "No objects" in stats |
