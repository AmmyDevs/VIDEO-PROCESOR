# 06 — Development

## Prerequisites

- Python 3.9+ (`python3 --version`)
- Node.js 18+ (`node --version`) — for Vite frontend
- ffmpeg (optional, wider video codec support): `sudo apt install ffmpeg`

## Backend Setup

```bash
cd model-b/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

On first run, `ultralytics` downloads `yolov8n.pt` (~6MB) automatically.

### Run Backend

```bash
cd model-b/backend
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

- API docs: http://localhost:8000/docs
- WebSocket: ws://localhost:8000/ws/{session_id}

## Frontend Setup

```bash
cd model-b/frontend
npm install
```

### Run Frontend (Development)

```bash
cd model-b/frontend
npm run dev
```

- Opens at http://localhost:5173
- Vite proxies API requests to backend at :8000

### Build Frontend (Production)

```bash
cd model-b/frontend
npm run build
# Output in dist/
# Backend serves dist/ as static files
```

## Running Both Together

```bash
# Terminal 1 — Backend
cd model-b/backend && source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 — Frontend
cd model-b/frontend
npm run dev
```

Or use `run.sh`:
```bash
chmod +x model-b/run.sh
./model-b/run.sh
```

## Quick Smoke Test

```bash
# 1. Backend running?
curl http://localhost:8000/docs

# 2. Upload a video
curl -F "file=@sample_videos/car.mp4" http://localhost:8000/upload

# 3. Open browser
xdg-open http://localhost:5173
```

## Hot Reload

- Backend: `--reload` flag watches Python files, auto-restarts
- Frontend: Vite HMR updates instantly on file save

## Deployment Notes

- Backend: `uvicorn main:app --host 0.0.0.0 --port 8000` (no --reload)
- Frontend: `npm run build`, serve `dist/` from backend as static files
- Or reverse proxy with nginx for production
