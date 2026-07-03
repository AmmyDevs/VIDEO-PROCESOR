# 04 — API Contract

> This document is filled after backend implementation. Endpoints below are the planned contract.

## Base URL

```
http://localhost:8000
```

## REST Endpoints

### POST /upload

Upload a video file for detection + tracking.

**Request:**
```
Content-Type: multipart/form-data
Body: file (video file — mp4, avi, mov, mkv)
```

**Response:**
```json
{
  "session_id": "abc123",
  "filename": "car.mp4",
  "size_bytes": 1048576,
  "message": "Upload successful"
}
```

**Errors:**
| Code | Reason |
|---|---|
| 400 | No file provided or invalid format |
| 413 | File too large (>100MB) |

---

### GET /video/{session_id}

Serve the uploaded video file for playback.

**Response:** Binary video stream (`Content-Type: video/mp4`)

**Errors:**
| Code | Reason |
|---|---|
| 404 | Session not found |

---

### GET /

Serve the frontend (Vite build output or index.html).

**Response:** HTML page

---

### GET /docs

FastAPI auto-generated Swagger UI. Available in development.

---

## WebSocket Protocol

### Connection

```
ws://localhost:8000/ws/{session_id}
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

**Stop detection:**
```json
{
  "action": "stop"
}
```

### Server → Client Messages

**Annotated frame (binary):**
- Type: Binary (JPEG bytes)
- Sent every frame (or every Nth frame based on frame_skip)

**Frame metadata (JSON, sent after each frame):**
```json
{
  "type": "frame_metadata",
  "frame_number": 42,
  "fps": 8.5,
  "objects_detected": 3,
  "tracks": [
    {
      "track_id": 1,
      "class": "car",
      "confidence": 0.89,
      "bbox": [1733, 1087, 2419, 1446]
    },
    {
      "track_id": 2,
      "class": "car",
      "confidence": 0.52,
      "bbox": [1415, 997, 1650, 1155]
    }
  ]
}
```

**Error:**
```json
{
  "type": "error",
  "message": "Video not found for session abc123"
}
```

### Connection Lifecycle

1. Client connects to `WS /ws/{session_id}`
2. Client sends `{"action": "start", "config": {...}}`
3. Server extracts frames, runs detect+track, sends binary JPEG + JSON metadata
4. Client sends `{"action": "stop"}` or closes connection
5. Server stops processing, closes WebSocket
