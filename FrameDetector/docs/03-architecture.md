# 03 — Architecture

## System Overview

```mermaid
graph TB
    subgraph Frontend["Frontend (Vite + TypeScript)"]
        UI[index.html]
        WS_Client[WebSocket Client]
        Canvas[Canvas Renderer]
        Controls[UI Controls]
    end

    subgraph Backend["Backend (FastAPI + Uvicorn)"]
        Router[API Router]
        Upload[POST /upload]
        Video[GET /video/id]
        WS_Handler[WS /ws/id]
        
        subgraph Pipeline["Detection + Tracking Pipeline"]
            Extract[Frame Extraction<br/>OpenCV]
            Preprocess[Preprocessing<br/>Resize/Normalize]
            Detect[YOLOv8n Inference<br/>Ultralytics]
            Track[ByteTrack<br/>ID Assignment]
            Annotate[Annotation<br/>Boxes + Labels + IDs]
            Encode[JPEG Encoding]
        end
    end

    Browser[Browser] --> UI
    UI --> Controls
    Controls -->|HTTP POST video| Upload
    Controls -->|WebSocket connect| WS_Handler
    Upload --> Router
    Video --> Router
    WS_Handler --> Extract
    Extract --> Preprocess
    Preprocess --> Detect
    Detect --> Track
    Track --> Annotate
    Annotate --> Encode
    Encode -->|Binary JPEG + JSON| WS_Client
    WS_Client --> Canvas
```

## Data Flow — File Upload

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant FastAPI
    participant OpenCV
    participant YOLO
    participant ByteTrack

    User->>Browser: Select video file
    Browser->>FastAPI: POST /upload (multipart)
    FastAPI->>FastAPI: Save to /tmp, generate session_id
    FastAPI-->>Browser: 200 {session_id}
    
    User->>Browser: Click "Start Detection"
    Browser->>FastAPI: WS /ws/{session_id}
    
    loop Each frame
        FastAPI->>OpenCV: cap.read()
        OpenCV-->>FastAPI: raw frame
        FastAPI->>YOLO: model.track(frame)
        YOLO-->>FastAPI: boxes, classes, scores, track_ids
        FastAPI->>ByteTrack: Associate IDs across frames
        ByteTrack-->>FastAPI: persistent track_ids
        FastAPI->>FastAPI: Draw boxes + labels + IDs
        FastAPI->>FastAPI: Encode to JPEG
        FastAPI-->>Browser: Binary JPEG
        FastAPI-->>Browser: JSON {fps, object_count, tracks}
        Browser->>Browser: Render on Canvas
    end
    
    User->>Browser: Click "Stop"
    Browser->>FastAPI: WS close
```

## Backend Internal Flow

```mermaid
flowchart TD
    A[WebSocket Connection] --> B[Load Video / Start Webcam]
    B --> C{Frame Available?}
    C -->|Yes| D[Read Frame - OpenCV]
    C -->|No| K[Close Connection]
    D --> E[Preprocess - Resize to 416x416]
    E --> F[YOLOv8n Inference + ByteTrack]
    F --> G[Get Detections: boxes, classes, scores, track_ids]
    G --> H[Draw Annotations on Original Frame]
    H --> I[Encode to JPEG]
    I --> J[Send Binary Frame + JSON Metadata]
    J --> C
```

## Tracking Lifecycle

```mermaid
stateDiagram-v2
    [*] --> New: Object enters frame
    New --> Tracked: ByteTrack assigns ID
    Tracked --> Tracked: Object moves, ID persists
    Tracked --> Occluded: Object partially hidden
    Occluded --> Tracked: Object reappears, ID restored
    Occluded --> Lost: Object exits for >30 frames
    Lost --> [*]: ID removed from active tracks
```

## Component Dependency Graph

```mermaid
graph LR
    main.py --> detector.py
    main.py --> tracker.py
    main.py --> utils.py
    detector.py --> ultralytics
    tracker.py --> detector.py
    utils.py --> cv2
    utils.py --> numpy
```
