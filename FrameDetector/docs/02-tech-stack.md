# 02 — Tech Stack

## Backend

| Layer | Choice | Version | Why |
|---|---|---|---|
| Web framework | **FastAPI** | 0.115+ | Async-native, WebSocket built-in, auto-docs at `/docs`, Pydantic validation |
| Server | **Uvicorn** | 0.34+ | ASGI server, production-ready, hot reload in dev |
| WebSocket | **websockets** | 16+ | Native WebSocket protocol, used by Uvicorn |
| Detection model | **YOLOv8n** (Ultralytics) | 8.4+ | Smallest YOLO8 variant, COCO pretrained, CPU-optimized |
| Tracking | **ByteTrack** (via Ultralytics) | Built-in | Kalman-based motion matching, no re-ID CNN needed, integrated with `model.track()` |
| Video frames | **OpenCV** | 5.0+ | Frame capture, resize, color conversion, drawing overlays |
| Arrays | **NumPy** | 2.4+ | Underpins OpenCV frame arrays |
| Multipart upload | **python-multipart** | 0.0+ | Required by FastAPI for file uploads |

### Alternatives Considered — Backend

| Option | Rejected Because |
|---|---|
| Flask | No native WebSocket, sync-only, needs flask-socketio add-on |
| Django | Heavy ORM/admin overhead, overkill for streaming detection |
| DeepSORT tracking | Requires re-ID CNN — too heavy for 8GB RAM CPU-only |
| SORT tracking | Loses ID on occlusion, no detection association |
| Centroid tracker | Loses ID easily, no motion prediction |

## Frontend

| Layer | Choice | Why |
|---|---|---|
| Build tool | **Vite** | Fast HMR, optimized production build, zero config |
| Language | **TypeScript** | Type safety on WebSocket messages, auto-completion |
| Framework | **Vanilla TS** | No React/Vue overhead, direct Canvas/WebSocket API |
| Styling | **CSS** | Simple layout, no Tailwind/SCSS needed |

### Alternatives Considered — Frontend

| Option | Rejected Because |
|---|---|
| React | Build complexity, node_modules bloat, overkill for simple video display |
| Vue | Same as React — framework overhead for a canvas + WebSocket page |
| Plain HTML/JS (no Vite) | No HMR, no type checking, no optimized production build |
| Streamlit (Model A approach) | Monolithic, can't demonstrate backend/frontend separation |

## Communication Protocol

| Protocol | Usage |
|---|---|
| **HTTP REST** | Video upload, static file serving |
| **WebSocket** | Real-time frame streaming (backend → frontend) |

## System Design

```
┌─────────────────────────────────────────────────────┐
│                   FRONTEND (Vite)                    │
│  index.html + TypeScript + Canvas overlay            │
│  WebSocket client → receives annotated frames        │
└──────────────────────┬──────────────────────────────┘
                       │ WebSocket (binary JPEG + JSON)
                       ▼
┌─────────────────────────────────────────────────────┐
│                  BACKEND (FastAPI)                    │
│  POST /upload → save video, return session_id        │
│  WS /ws/{id}  → extract frames → detect → track     │
│                  → annotate → send back               │
│                                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ OpenCV   │→ │ YOLOv8n  │→ │ ByteTrack        │  │
│  │ frames   │  │ detect   │  │ assign IDs       │  │
│  └──────────┘  └──────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────┘
```
