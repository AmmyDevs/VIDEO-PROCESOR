# 02 — Page Design

## App Name

**G4 Detector** — Group 4 Object Detection & Tracking

## Theme: Sahara

Warm, minimal, desert-inspired. Clean surfaces with terracotta accents.

### Color Palette

| Token | Hex | Usage |
|---|---|---|
| `primary` | `#c2652a` | Buttons, active states, accents |
| `primary-light` | `#e8935a` | Hover states, highlights |
| `primary-dark` | `#8b4513` | Pressed states |
| `on-primary` | `#ffffff` | Text on primary backgrounds |
| `background` | `#fffbff` | Page background |
| `on-background` | `#201a18` | Body text |
| `surface` | `#ffffff` | Cards, panels |
| `surface-dim` | `#f5f0eb` | Secondary surfaces |
| `on-surface` | `#201a18` | Text on surfaces |
| `outline` | `#85736b` | Borders, dividers |
| `outline-variant` | `#d8c2b9` | Light borders |
| `error` | `#ba1a1a` | Error states |
| `success` | `#2e7d32` | Connected, running |
| `warning` | `#ed6c02` | Paused, warning |

### Typography

| Role | Font | Weight | Size |
|---|---|---|---|
| Heading | Inter | 700 | 1.5rem / 2rem |
| Subheading | Inter | 600 | 1.125rem |
| Body | Inter | 400 | 0.875rem |
| Mono | JetBrains Mono | 400 | 0.8125rem |
| Label | Inter | 500 | 0.75rem |

### Tailwind Config Extension

```ts
// tailwind.config.ts
colors: {
  sahara: {
    50:  '#fffbff',
    100: '#f5f0eb',
    200: '#d8c2b9',
    300: '#c2652a',
    400: '#e8935a',
    500: '#8b4513',
    600: '#85736b',
    700: '#201a18',
    800: '#ba1a1a',
    900: '#2e7d32',
  }
}
```

---

## App Structure: Single Page, Two States

The app is a **single page** with two visual states. No routing needed.

```
┌─────────────────────────────────────────────────────┐
│  STATE 1: UPLOAD (no session active)                │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │           Header: G4 Detector logo            │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │                                               │  │
│  │           Upload Zone (centered)              │  │
│  │                                               │  │
│  │   ┌─────────────────────────────────────┐     │  │
│  │   │  Drag & drop area or browse button  │     │  │
│  │   │  Accepted: mp4, avi, mov, mkv, webm │     │  │
│  │   │  Max: 500MB                         │     │  │
│  │   └─────────────────────────────────────┘     │  │
│  │                                               │  │
│  │   Or try a sample: [car] [butterfly] [fire]   │  │
│  │                                               │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
└─────────────────────────────────────────────────────┘

                    ↓ upload ↓

┌─────────────────────────────────────────────────────┐
│  STATE 2: DETECTION WORKSPACE (session active)      │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │  Header: G4 Detector    [status: Connected]   │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
│  ┌──────────────────────────┬──────────────────┐    │
│  │                          │   Controls       │    │
│  │                          │                  │    │
│  │    Canvas (annotated     │  Confidence: ──● │    │
│  │    video frames)         │  Frame Skip: ──● │    │
│  │                          │  Resolution: ──● │    │
│  │    ┌──────────────────┐  │                  │    │
│  │    │                  │  │  [▶ Start]       │    │
│  │    │   Live detection │  │  [⏹ Stop]        │    │
│  │    │   overlay        │  │  [🔄 Reset]       │    │
│  │    │                  │  │                  │    │
│  │    └──────────────────┘  │──────────────────│    │
│  │                          │   Stats          │    │
│  │                          │                  │    │
│  │                          │  FPS: 8.5        │    │
│  │                          │  Objects: 3      │    │
│  │                          │  Tracks: 3       │    │
│  │                          │  Time: 00:42     │    │
│  │                          │                  │    │
│  │                          │──────────────────│    │
│  │                          │   Track List     │    │
│  │                          │                  │    │
│  │                          │  #1 car  0.89    │    │
│  │                          │  #2 car  0.52    │    │
│  │                          │  #3 dog  0.71    │    │
│  │                          │                  │    │
│  └──────────────────────────┴──────────────────┘    │
│                                                     │
│  ┌───────────────────────────────────────────────┐  │
│  │  Footer: © Group 4 · Model B · YOLOv8n       │  │
│  └───────────────────────────────────────────────┘  │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### Header
- G4 Detector logo (left)
- Connection status badge (right): green dot + "Connected" / red dot + "Disconnected"
- Compact, fixed height

### Upload Zone (State 1)
- Centered card with dashed border
- Drag-and-drop area with icon
- File input button (styled)
- Accepted formats text
- Sample video quick-select buttons

### Canvas Panel (State 2)
- Receives JPEG frames from WebSocket
- Draws them on `<canvas>` element
- Maintains aspect ratio
- No frontend-drawn overlays — backend sends pre-annotated frames

### Controls Panel (State 2)
- **Confidence slider**: 0.1–1.0, step 0.05, default 0.4
- **Frame Skip slider**: 1–10, step 1, default 1
- **Resolution dropdown**: 320, 416, 512, 640 (default 416)
- **Start button**: Sends `{"action": "start", "config": {...}}`, disabled when already running
- **Stop button**: Sends `{"action": "stop"}`, disabled when not running
- **Reset button**: Closes WS, clears canvas, returns to upload state

### Stats Panel (State 2)
- Real-time FPS counter
- Objects detected count
- Active tracks count
- Elapsed time

### Track List (State 2)
- Scrollable list of current detections
- Each row: track_id (colored dot), class name, confidence bar
- Updates every frame
- Color-coded by track_id (matches backend annotation colors)

---

## Interaction Flow

```
1. User lands on Upload view
2. User drops file or clicks browse → file selected
3. Frontend shows "Uploading..." → POST /upload
4. On success → transition to Detection workspace
5. Canvas shows black frame with "Ready" text
6. User adjusts sliders (optional)
7. User clicks Start
8. Frontend opens WS /ws/{session_id}
9. Sends {"action": "start", "config": {...}}
10. Receives binary JPEG → draws on canvas
11. Receives JSON metadata → updates stats + track list
12. Loop continues until user clicks Stop
13. User clicks Stop → sends {"action": "stop"}
14. Canvas freezes on last frame
15. User can click Start again (reconnects WS)
16. User clicks Reset → clears session, returns to Upload
```

---

## Responsive Behavior

| Breakpoint | Layout |
|---|---|
| ≥1024px (desktop) | Canvas + side panel (2-column) |
| <1024px (tablet/mobile) | Canvas full-width, controls below canvas (stacked) |

---

## Micro-Interactions

| Element | Interaction |
|---|---|
| Upload zone | Scale up 1.02 on drag-over, border turns primary |
| Start button | Pulse animation while processing |
| Track list items | Fade in on new track, fade out on track lost |
| FPS counter | Color shifts: green (>10), yellow (5-10), red (<5) |
| Connection badge | Pulse animation on reconnect |
