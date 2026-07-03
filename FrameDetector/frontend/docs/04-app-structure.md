# 04 — App Structure

## Folder Tree

```
model-b/frontend/
├── public/
│   ├── favicon.svg                    # Browser tab icon (32x32)
│   └── icon.svg                       # App icon / PWA (180x180)
│
├── src/
│   ├── main.tsx                       # React entry — renders <App />
│   ├── App.tsx                        # Root — view switch based on store
│   ├── types.ts                       # Track, Config, UploadResponse, etc.
│   ├── store.ts                       # Zustand store — all app state
│   │
│   ├── services/
│   │   ├── api.ts                     # POST /upload, GET /video/{id}
│   │   └── ws.ts                      # WebSocket client class
│   │
│   ├── components/
│   │   ├── Header.tsx                 # Logo + connection badge
│   │   ├── Footer.tsx                 # App footer
│   │   │
│   │   ├── UploadView.tsx             # Upload state container
│   │   ├── UploadZone.tsx             # Drag-and-drop + file browse
│   │   └── SampleVideos.tsx           # Quick-select sample buttons
│   │
│   │   ├── DetectionWorkspace.tsx     # Detection state container
│   │   ├── CanvasPanel.tsx            # <canvas> receiving JPEG frames
│   │   ├── ControlsPanel.tsx          # Sliders + Start/Stop/Reset
│   │   ├── StatsPanel.tsx             # FPS, objects, tracks, time
│   │   ├── TrackList.tsx              # Scrollable track list
│   │   └── TrackItem.tsx              # Single track row
│   │
│   │   └── ui/                        # Reusable primitives
│   │       ├── Slider.tsx             # Styled range input
│   │       ├── Button.tsx             # Button variants
│   │       ├── Badge.tsx              # Status badge
│   │       └── Select.tsx             # Styled select
│   │
│   └── lib/
│       ├── constants.ts               # COCO classes, colors, defaults
│       └── hooks.ts                   # useDetectionSocket (optional)
│
├── index.html                         # Vite HTML entry
├── package.json                       # Dependencies + scripts
├── vite.config.ts                     # Vite config + proxy
├── tailwind.config.ts                 # Sahara theme tokens
├── postcss.config.js                  # Tailwind + autoprefixer
├── tsconfig.json                      # Strict TypeScript
├── tsconfig.node.json                 # Node types for config files
├── .eslintrc.cjs                      # ESLint config
├── .prettierrc                        # Prettier config
└── docs/
    ├── 01-backend-handoff.md          # API contract for frontend
    ├── 02-page-design.md              # Visual design + layout
    ├── 03-architecture.md             # System architecture
    └── 04-app-structure.md            # This file
```

## File Count Summary

| Category | Files |
|---|---|
| Config | 7 (vite, tailwind, postcss, tsconfig x2, eslint, prettier) |
| Entry | 2 (index.html, main.tsx) |
| Core | 3 (App.tsx, store.ts, types.ts) |
| Services | 2 (api.ts, ws.ts) |
| Components | 14 (Header, Footer, UploadView, UploadZone, SampleVideos, DetectionWorkspace, CanvasPanel, ControlsPanel, StatsPanel, TrackList, TrackItem, Slider, Button, Badge, Select) |
| Lib | 2 (constants.ts, hooks.ts) |
| Public | 2 (favicon.svg, icon.svg) |
| Docs | 4 (handoff, design, architecture, structure) |
| **Total** | **~35 files** |

---

## Script Commands

```json
{
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "lint": "eslint . --ext .ts,.tsx",
    "format": "prettier --write \"src/**/*.{ts,tsx}\""
  }
}
```

## Vite Proxy Config

```ts
// vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/upload": "http://localhost:8000",
      "/video": "http://localhost:8000",
      "/ws": {
        target: "ws://localhost:8000",
        ws: true,
      },
      "/docs": "http://localhost:8000",
    },
  },
  build: {
    outDir: "dist",
  },
});
```

## Production Deployment

```bash
cd model-b/frontend
bun run build              # Outputs to dist/
# Backend serves dist/ as static files
# Single server on :8000 serves everything
```
