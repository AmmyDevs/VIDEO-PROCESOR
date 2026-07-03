import { useEffect, useRef, useCallback } from "react";
import { useStore } from "../store";
import { DetectionSocket } from "../services/ws";

const socket = new DetectionSocket();

export function CanvasPanel() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const imgRef = useRef<HTMLImageElement | null>(null);
  const objectUrlRef = useRef<string | null>(null);
  const sessionId = useStore((s) => s.sessionId);
  const status = useStore((s) => s.status);
  const config = useStore((s) => s.config);
  const setStatus = useStore((s) => s.setStatus);
  const setError = useStore((s) => s.setError);
  const updateFrameData = useStore((s) => s.updateFrameData);

  const drawFrame = useCallback((blob: Blob) => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    if (objectUrlRef.current) {
      URL.revokeObjectURL(objectUrlRef.current);
    }
    const url = URL.createObjectURL(blob);
    objectUrlRef.current = url;

    const img = imgRef.current ?? new Image();
    imgRef.current = img;
    img.onload = () => {
      if (canvas.width !== img.naturalWidth || canvas.height !== img.naturalHeight) {
        canvas.width = img.naturalWidth;
        canvas.height = img.naturalHeight;
      }
      ctx.drawImage(img, 0, 0);
    };
    img.src = url;
  }, []);

  // Connect once when sessionId is set — never re-run on status change
  useEffect(() => {
    if (!sessionId) return;

    socket.onFrame(drawFrame);
    socket.onMetadata((data) => {
      updateFrameData(data.fps, data.objects_detected, data.tracks);
    });
    socket.onError((msg) => {
      setError(msg);
    });
    socket.onStatus((connected) => {
      if (!connected) {
        setStatus("disconnected");
      }
    });

    socket.connect(sessionId);

    return () => {
      socket.disconnect();
      if (objectUrlRef.current) {
        URL.revokeObjectURL(objectUrlRef.current);
        objectUrlRef.current = null;
      }
    };
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  // Send start/stop without reconnecting
  useEffect(() => {
    if (status === "detecting") {
      socket.start(config);
    } else if (status === "connected") {
      socket.stop();
    }
  }, [status, config]);

  return (
    <div className="flex-1 flex items-center justify-center bg-sahara-700 rounded-xl overflow-hidden min-h-[300px] relative">
      <canvas
        ref={canvasRef}
        className="max-w-full max-h-full object-contain"
      />
      {status !== "detecting" && (
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <p className="text-sahara-200/60 text-sm font-medium">
            {status === "connected" ? "Ready — press Start" : "Connecting..."}
          </p>
        </div>
      )}
    </div>
  );
}

export { socket };
