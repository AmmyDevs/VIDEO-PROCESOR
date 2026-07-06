import asyncio
import json
import logging
import os
import time
import uuid
from pathlib import Path

import cv2
from fastapi import FastAPI, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

SAMPLE_DIR = Path(__file__).parent / "sample_videos"
SAMPLE_DIR.mkdir(exist_ok=True)

from detector import detect_and_track
from utils import draw_detections, encode_jpeg

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="FrameDetector — Object Detection + Tracking")

# Local development: permit all origins so Vite proxy and direct calls both work.
# allow_credentials MUST stay False when allow_origins=["*"] (browser security rule).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False,
)

# Serve sample videos as static files so frontend can fetch /sample_videos/<name>
app.mount("/sample_videos", StaticFiles(directory=str(SAMPLE_DIR)), name="sample_videos")

UPLOAD_DIR = Path("/tmp/framedetector_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

sessions: dict[str, Path] = {}


# ─── Health ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "sessions": len(sessions)}


# ─── Upload ────────────────────────────────────────────────────────────────────

@app.post("/upload")
async def upload_video(file: UploadFile):
    allowed = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
    ext = Path(file.filename or "").suffix.lower()
    if ext not in allowed:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid format '{ext}'. Allowed: {sorted(allowed)}"},
        )

    session_id = uuid.uuid4().hex[:8]
    dest = UPLOAD_DIR / f"{session_id}{ext}"
    content = await file.read()

    if len(content) > 500 * 1024 * 1024:
        return JSONResponse(status_code=413, content={"error": "File too large (max 500 MB)"})

    dest.write_bytes(content)
    sessions[session_id] = dest
    logger.info("Uploaded '%s' → session %s (%d bytes)", file.filename, session_id, len(content))

    return {
        "session_id": session_id,
        "filename": file.filename,
        "size_bytes": len(content),
        "message": "Upload successful",
    }


# ─── Video download ─────────────────────────────────────────────────────────────

@app.get("/video/{session_id}")
async def get_video(session_id: str):
    path = sessions.get(session_id)
    if not path or not path.exists():
        return JSONResponse(status_code=404, content={"error": "Session not found"})
    return FileResponse(path, media_type="video/mp4")


# ─── WebSocket streaming ────────────────────────────────────────────────────────

def _read_and_process(cap: cv2.VideoCapture, conf: float) -> tuple[bool, bytes | None, list]:
    """Blocking: read one frame, run YOLO, encode JPEG. Runs in a thread."""
    ret, frame = cap.read()
    if not ret:
        return False, None, []
    detections = detect_and_track(frame, conf=conf)
    annotated = draw_detections(frame, detections)
    jpeg = encode_jpeg(annotated, quality=80)
    return True, jpeg, detections


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()
    logger.info("WS connected: session=%s", session_id)

    path = sessions.get(session_id)
    if not path or not path.exists():
        await websocket.send_json({"type": "error", "message": f"Session {session_id} not found"})
        await websocket.close()
        return

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        await websocket.send_json({"type": "error", "message": "Cannot open video file"})
        await websocket.close()
        return

    # State
    running = False
    frame_number = 0
    conf = 0.4
    frame_skip = 1

    # FPS tracking — count frames over a rolling 1-second window
    fps_window_start = time.monotonic()
    fps_frame_count = 0
    fps = 0.0

    try:
        while True:
            # ── Waiting for "start" ──────────────────────────────────────────
            if not running:
                try:
                    msg = await asyncio.wait_for(websocket.receive_text(), timeout=5.0)
                    data = json.loads(msg)
                    action = data.get("action")
                    if action == "start":
                        cfg = data.get("config", {})
                        conf = float(cfg.get("confidence", 0.4))
                        frame_skip = int(cfg.get("frame_skip", 1))
                        running = True
                        frame_number = 0
                        fps_window_start = time.monotonic()
                        fps_frame_count = 0
                        fps = 0.0
                        logger.info("Session %s: detection started (conf=%.2f, skip=%d)", session_id, conf, frame_skip)
                    elif action == "stop":
                        logger.info("Session %s: received stop", session_id)
                        break
                except asyncio.TimeoutError:
                    continue
                continue

            # ── Check for control messages (non-blocking) ────────────────────
            try:
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=0.0)
                data = json.loads(msg)
                action = data.get("action")
                if action == "stop":
                    running = False
                    await websocket.send_json({"type": "stopped"})
                    logger.info("Session %s: detection stopped", session_id)
                    continue
                elif action == "start":
                    # hot-reload config while running
                    cfg = data.get("config", {})
                    conf = float(cfg.get("confidence", conf))
                    frame_skip = int(cfg.get("frame_skip", frame_skip))
            except asyncio.TimeoutError:
                pass

            # ── Read + process frame in thread (non-blocking) ────────────────
            frame_number += 1
            if frame_number % frame_skip != 0:
                # Still advance the cap without processing
                ret, _ = await asyncio.to_thread(cap.read)
                if not ret:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    frame_number = 0
                continue

            ret, jpeg, detections = await asyncio.to_thread(
                _read_and_process, cap, conf
            )
            if not ret:
                # Loop video
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                frame_number = 0
                continue

            # ── FPS calculation ──────────────────────────────────────────────
            fps_frame_count += 1
            now = time.monotonic()
            elapsed = now - fps_window_start
            if elapsed >= 1.0:
                fps = fps_frame_count / elapsed
                fps_window_start = now
                fps_frame_count = 0

            # ── Send frame + metadata ────────────────────────────────────────
            await websocket.send_bytes(jpeg)
            await websocket.send_json({
                "type": "frame_metadata",
                "fps": round(fps, 1),
                "objects_detected": len(detections),
                "tracks": [
                    {
                        "track_id": d["track_id"],
                        "class": d["label"],
                        "confidence": round(d["confidence"], 3),
                        "bbox": list(d["bbox"]),
                    }
                    for d in detections
                ],
            })

    except WebSocketDisconnect:
        logger.info("Session %s: client disconnected", session_id)
    except Exception as exc:
        logger.exception("Session %s: unhandled error: %s", session_id, exc)
        try:
            await websocket.send_json({"type": "error", "message": str(exc)})
        except Exception:
            pass
    finally:
        cap.release()
        logger.info("Session %s: cap released", session_id)


# ─── Frontend (Vite build output) ────────────────────────────────────────────────

FRONTEND_DIR = Path(__file__).parent.parent / "frontend" / "dist"

if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="static_assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        file = FRONTEND_DIR / full_path
        if file.is_file():
            return FileResponse(file)
        return FileResponse(FRONTEND_DIR / "index.html")
else:
    @app.get("/")
    async def root_fallback():
        return HTMLResponse(
            content="""
            <html>
            <head><title>FrameDetector</title></head>
            <body style="font-family:monospace;background:#0f0f17;color:#e0e0e0;padding:40px">
                <h1>FrameDetector — Object Detection + Tracking</h1>
                <p>Backend running. API docs: <a href="/docs" style="color:#00d4ff">/docs</a></p>
                <p>Health: <a href="/health" style="color:#00d4ff">/health</a></p>
                <p>WebSocket: <code>ws://localhost:8000/ws/{session_id}</code></p>
                <p><em>Frontend not built yet. Run <code>cd frontend && bun run build</code></em></p>
            </body>
            </html>
            """,
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
