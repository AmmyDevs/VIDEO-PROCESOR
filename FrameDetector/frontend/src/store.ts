import { create } from "zustand";
import type { ConnectionStatus, DetectionConfig, Track } from "./types";

interface AppState {
  sessionId: string | null;
  filename: string | null;
  status: ConnectionStatus;
  error: string | null;
  config: DetectionConfig;
  fps: number;
  objectCount: number;
  tracks: Track[];
  // Backend health — polled independently of any session
  backendOnline: boolean;
  setBackendOnline: (online: boolean) => void;
  setSession: (id: string, name: string) => void;
  setStatus: (status: ConnectionStatus) => void;
  setError: (error: string | null) => void;
  updateConfig: (partial: Partial<DetectionConfig>) => void;
  updateFrameData: (fps: number, objectCount: number, tracks: Track[]) => void;
  reset: () => void;
}

const initial: Pick<
  AppState,
  "sessionId" | "filename" | "status" | "error" | "config" | "fps" | "objectCount" | "tracks" | "backendOnline"
> = {
  sessionId: null,
  filename: null,
  status: "idle",
  error: null,
  config: { confidence: 0.4, frameSkip: 1, resolution: 416 },
  fps: 0,
  objectCount: 0,
  tracks: [],
  backendOnline: false,
};

export const useStore = create<AppState>((set) => ({
  ...initial,
  setBackendOnline: (backendOnline) => set({ backendOnline }),
  setSession: (sessionId, filename) =>
    set({ sessionId, filename, status: "connected", error: null }),
  setStatus: (status) => set({ status }),
  setError: (error) => set({ error, status: "error" }),
  updateConfig: (partial) =>
    set((s) => ({ config: { ...s.config, ...partial } })),
  updateFrameData: (fps, objectCount, tracks) =>
    set({ fps, objectCount, tracks }),
  reset: () => set({ ...initial }),
}));

