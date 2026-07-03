import asyncio
import json
import os
import time
import uuid
from pathlib import Path

import cv2
from fastapi import FastAPI, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from detector import detect_and_track
from utils import draw_detections, encode_jpeg

app = FastAPI(title="Model B — Object Detection + Tracking")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("/tmp/model_b_uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

sessions: dict[str, Path] = {}


@app.post("/upload")
async def upload_video(file: UploadFile):
    allowed = {".mp4", ".avi", ".mov", ".mkv", ".webm"}
    ext = Path(file.filename or "").suffix.lower()
    if ext not in allowed:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid format '{ext}'. Allowed: {allowed}"},
        )

    session_id = uuid.uuid4().hex[:8]
    dest = UPLOAD_DIR / f"{session_id}{ext}"
    content = await file.read()

    if len(content) > 500 * 1024 * 1024:
        return JSONResponse(status_code=413, content={"error": "File too large (max 500MB)"})

    dest.write_bytes(content)
    sessions[session_id] = dest

    return {
        "session_id": session_id,
        "filename": file.filename,
        "size_bytes": len(content),
        "message": "Upload successful",
    }


@app.get("/video/{session_id}")
async def get_video(session_id: str):
    path = sessions.get(session_id)
    if not path or not path.exists():
        return JSONResponse(status_code=404, content={"error": "Session not found"})
    return FileResponse(path, media_type="video/mp4")


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    await websocket.accept()

    path = sessions.get(session_id)
    if not path or not path.exists():
        await websocket.send_json({"type": "error", "message": f"Session {session_id} not found"})
        await websocket.close()
        return

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        await websocket.send_json({"type": "error", "message": "Cannot open video"})
        await websocket.close()
        return

    running = False
    frame_number = 0
    fps_timer = time.time()
    fps = 0.0
    conf = 0.4
    frame_skip = 1

    try:
        while True:
            if not running:
                try:
                    msg = await asyncio.wait_for(websocket.receive_text(), timeout=5.0)
                    data = json.loads(msg)
                    action = data.get("action")
                    if action == "start":
                        config = data.get("config", {})
                        conf = config.get("confidence", 0.4)
                        frame_skip = config.get("frame_skip", 1)
                        running = True
                        fps_timer = time.time()
                        frame_number = 0
                        continue
                    if action == "stop":
                        break
                except asyncio.TimeoutError:
                    continue

            try:
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=0.1)
                data = json.loads(msg)
                if data.get("action") == "stop":
                    running = False
                    continue
            except asyncio.TimeoutError:
                pass

            ret, frame = cap.read()
            if not ret:
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            frame_number += 1
            if frame_number % frame_skip != 0:
                continue

            detections = detect_and_track(frame, conf=conf)
            annotated = draw_detections(frame, detections)
            jpeg = encode_jpeg(annotated, quality=80)

            now = time.time()
            if now - fps_timer >= 1.0:
                fps = frame_number / (now - fps_timer + 0.001)
                fps_timer = now
                frame_number = 0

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

    except (WebSocketDisconnect, Exception):
        pass
    finally:
        cap.release()


@app.get("/")
async def root():
    return HTMLResponse(
        content="""
        <html>
        <head><title>Model B</title></head>
        <body style="font-family:monospace;background:#1a1a2e;color:#e0e0e0;padding:40px">
            <h1>Model B — Object Detection + Tracking</h1>
            <p>Backend running. API docs: <a href="/docs" style="color:#00d4ff">/docs</a></p>
            <p>WebSocket endpoint: <code>ws://localhost:8000/ws/{session_id}</code></p>
        </body>
        </html>
        """,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
