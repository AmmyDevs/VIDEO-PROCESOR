import type { DetectionConfig, FrameMetadata } from "../types";

type FrameCallback = (blob: Blob) => void;
type MetadataCallback = (data: FrameMetadata) => void;
type ErrorCallback = (message: string) => void;
type StatusCallback = (connected: boolean) => void;

export class DetectionSocket {
  private ws: WebSocket | null = null;
  private onFrameCb: FrameCallback | null = null;
  private onMetadataCb: MetadataCallback | null = null;
  private onErrorCb: ErrorCallback | null = null;
  private onStatusCb: StatusCallback | null = null;
  // When we close the WS ourselves (cleanup / reconnect) we do NOT want the
  // onerror / onclose callbacks to fire error toasts or set "disconnected" state.
  private intentionalClose = false;

  onFrame(cb: FrameCallback): void {
    this.onFrameCb = cb;
  }

  onMetadata(cb: MetadataCallback): void {
    this.onMetadataCb = cb;
  }

  onError(cb: ErrorCallback): void {
    this.onErrorCb = cb;
  }

  onStatus(cb: StatusCallback): void {
    this.onStatusCb = cb;
  }

  connect(sessionId: string): void {
    // Close any existing socket silently before opening a new one
    if (this.ws) {
      this.intentionalClose = true;
      this.ws.close();
      this.ws = null;
    }
    this.intentionalClose = false;

    // Direct connection to the FastAPI backend — same localhost, no CORS.
    // Vite's WS proxy conflicts with its own HMR socket on the same port.
    const url = `ws://localhost:8000/ws/${sessionId}`;
    this.ws = new WebSocket(url);

    this.ws.onopen = () => {
      this.onStatusCb?.(true);
    };

    this.ws.onmessage = (event) => {
      if (typeof event.data === "string") {
        try {
          const parsed: FrameMetadata | { type: string; message: string } =
            JSON.parse(event.data);
          if (parsed.type === "frame_metadata") {
            this.onMetadataCb?.(parsed as FrameMetadata);
          } else if (parsed.type === "error") {
            this.onErrorCb?.((parsed as { type: string; message: string }).message);
          }
        } catch {
          // ignore non-JSON
        }
      } else if (event.data instanceof Blob) {
        this.onFrameCb?.(event.data);
      }
    };

    this.ws.onclose = () => {
      // Only propagate to the UI if this was NOT an intentional close
      if (!this.intentionalClose) {
        this.onStatusCb?.(false);
      }
    };

    this.ws.onerror = () => {
      // Suppress errors caused by programmatic close (StrictMode cleanup, reconnect).
      // The browser fires onerror when close() is called on a CONNECTING socket.
      if (!this.intentionalClose) {
        this.onErrorCb?.("WebSocket connection failed");
        this.onStatusCb?.(false);
      }
    };
  }

  start(config: DetectionConfig): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    this.ws.send(
      JSON.stringify({
        action: "start",
        config: {
          confidence: config.confidence,
          frame_skip: config.frameSkip,
          resolution: config.resolution,
        },
      }),
    );
  }

  stop(): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    this.ws.send(JSON.stringify({ action: "stop" }));
  }

  disconnect(): void {
    if (this.ws) {
      this.intentionalClose = true;
      this.ws.close();
      this.ws = null;
    }
  }
}

