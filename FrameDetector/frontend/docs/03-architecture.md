# 03 — Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        BROWSER                              │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                  React App (Vite)                    │    │
│  │                                                     │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │    │
│  │  │ Upload   │  │ Detection│  │ Zustand Store     │  │    │
│  │  │ View     │→ │ Workspace│→ │                   │  │    │
│  │  │          │  │          │  │ - sessionId       │  │    │
│  │  └──────────┘  └──────────┘  │ - status          │  │    │
│  │                              │ - config          │  │    │
│  │                              │ - fps             │  │    │
│  │                              │ - tracks[]        │  │    │
│  │                              │ - objectCount     │  │    │
│  │                              └──────────────────┘  │    │
│  │                                      │             │    │
│  │  ┌───────────────────────────────────┼──────────┐  │    │
│  │  │           Services Layer          │          │  │    │
│  │  │  ┌─────────────┐  ┌──────────────▼───────┐  │  │    │
│  │  │  │ api.ts      │  │ ws.ts                │  │  │    │
│  │  │  │ fetch/upload│  │ WebSocket client     │  │  │    │
│  │  │  └─────────────┘  └──────────────────────┘  │  │    │
│  │  └──────────────────────────────────────────────┘  │    │
│  └─────────────────────────────────────────────────────┘    │
│                          │                                  │
│              HTTP + WebSocket                               │
└──────────────────────┼──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    FASTAPI SERVER (:8000)                    │
│                                                             │
│  POST /upload → save file → return session_id               │
│  GET  /video/{id} → serve video binary                      │
│  WS   /ws/{id} → extract → detect → track → annotate →     │
│                   JPEG encode → send binary + JSON           │
└─────────────────────────────────────────────────────────────┘
```

---

## Data Flow

### Upload Flow

```
User drops file
  → UploadView handler
  → FormData.append("file", file)
  → POST /upload (fetch)
  → Response: { session_id, filename, size_bytes }
  → Zustand store: setSession(session_id)
  → Transition to DetectionWorkspace
```

### Detection Flow

```
DetectionWorkspace mounts
  → Open WebSocket: ws://localhost:8000/ws/{session_id}
  → On open: send { action: "start", config: { confidence, frame_skip, resolution } }

  Loop (server-driven):
    → Receive binary message (JPEG bytes)
    → Create Blob from bytes
    → Create object URL
    → Draw on <canvas> via Image element
    → Release previous object URL

    → Receive text message (JSON metadata)
    → Parse: { fps, objects_detected, tracks[] }
    → Update Zustand store: setFps(), setTracks(), setObjectCount()

  User clicks Stop:
    → Send { action: "stop" }
    → Close WebSocket
    → Canvas freezes on last frame
```

### Reset Flow

```
User clicks Reset
  → Close WebSocket (if open)
  → Clear Zustand store
  → Transition back to UploadView
```

---

## Zustand Store Schema

```ts
interface AppState {
  // Session
  sessionId: string | null;
  filename: string | null;

  // Connection
  status: "idle" | "uploading" | "connected" | "detecting" | "disconnected" | "error";
  error: string | null;

  // Config
  config: {
    confidence: number;   // 0.1–1.0, default 0.4
    frameSkip: number;    // 1–10, default 1
    resolution: number;   // 320|416|512|640, default 416
  };

  // Live data (updated every frame)
  fps: number;
  objectCount: number;
  tracks: Track[];

  // Actions
  setSession: (id: string, name: string) => void;
  setStatus: (status: AppState["status"]) => void;
  setError: (error: string | null) => void;
  updateConfig: (partial: Partial<AppState["config"]>) => void;
  updateFrameData: (fps: number, objectCount: number, tracks: Track[]) => void;
  reset: () => void;
}

interface Track {
  track_id: number;
  class: string;
  confidence: number;
  bbox: [number, number, number, number];
}
```

---

## Service Layer

### `api.ts` — REST Communication

```ts
// Responsibilities:
// - POST /upload (multipart form data)
// - GET /video/{id} (returns URL string for <video> src)
// - Error handling (400, 413, 404)

async function uploadVideo(file: File): Promise<UploadResponse>
function getVideoUrl(sessionId: string): string
```

### `ws.ts` — WebSocket Communication

```ts
// Responsibilities:
// - Connect to ws://localhost:8000/ws/{session_id}
// - Send start/stop commands
// - Receive binary frames + JSON metadata
// - Parse and dispatch to store
// - Handle reconnection
// - Clean disconnect

class DetectionSocket {
  connect(sessionId: string): void
  start(config: DetectionConfig): void
  stop(): void
  disconnect(): void
  onFrame(callback: (blob: Blob) => void): void
  onMetadata(callback: (data: FrameMetadata) => void): void
  onError(callback: (error: string) => void): void
}
```

---

## Component Tree

```
App
├── Header
│   ├── Logo
│   └── ConnectionBadge
│
├── UploadView (when status === "idle" | "uploading")
│   ├── UploadZone
│   │   ├── DropArea
│   │   └── FileInput
│   └── SampleVideos
│
└── DetectionWorkspace (when status !== "idle" && sessionId !== null)
    ├── CanvasPanel
    │   └── <canvas> (receives JPEG frames)
    ├── Sidebar
    │   ├── ControlsPanel
    │   │   ├── ConfidenceSlider
    │   │   ├── FrameSkipSlider
    │   │   ├── ResolutionSelect
    │   │   └── ActionButtons (Start / Stop / Reset)
    │   ├── StatsPanel
    │   │   ├── FpsCounter
    │   │   ├── ObjectCount
    │   │   ├── TrackCount
    │   │   └── ElapsedTime
    │   └── TrackList
    │       └── TrackItem[] (one per active track)
    └── Footer
```

---

## File Module Map

| File | Responsibility |
|---|---|
| `src/main.tsx` | React entry point, renders `<App />` |
| `src/App.tsx` | Root component, view routing based on store status |
| `src/store.ts` | Zustand store — all app state |
| `src/types.ts` | Shared TypeScript types (Track, Config, etc.) |
| `src/services/api.ts` | REST calls (upload, video URL) |
| `src/services/ws.ts` | WebSocket client class |
| `src/components/Header.tsx` | App header with logo + status badge |
| `src/components/UploadView.tsx` | Upload state container |
| `src/components/UploadZone.tsx` | Drag-and-drop + file browse |
| `src/components/SampleVideos.tsx` | Quick-select sample video buttons |
| `src/components/DetectionWorkspace.tsx` | Detection state container |
| `src/components/CanvasPanel.tsx` | Canvas rendering of JPEG frames |
| `src/components/ControlsPanel.tsx` | Sliders + action buttons |
| `src/components/StatsPanel.tsx` | FPS, object count, tracks |
| `src/components/TrackList.tsx` | Scrollable track list |
| `src/components/TrackItem.tsx` | Single track row |
| `src/components/Footer.tsx` | App footer |
| `src/lib/constants.ts` | COCO class names, color map, defaults |

---

## Conventions

| Rule | Detail |
|---|---|
| No inline styles | All styling via Tailwind utility classes |
| No axios | Native `fetch` for REST, native `WebSocket` for WS |
| Single store | One Zustand store, no nested stores |
| Component naming | PascalCase, one component per file |
| Service isolation | All API/WS logic in `services/`, never in components |
| Type safety | All props, state, and API responses typed |
| No `any` | Strict TypeScript — explicit types everywhere |
