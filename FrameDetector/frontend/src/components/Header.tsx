import { Radio, AlertTriangle } from "lucide-react";
import { Badge } from "./ui/Badge";
import { useStore } from "../store";

export function Header() {
  const status = useStore((s) => s.status);
  const backendOnline = useStore((s) => s.backendOnline);

  const isDetecting = status === "detecting";
  const isUploading = status === "uploading";

  return (
    <header className="flex items-center justify-between px-6 py-3 border-b border-sahara-200 bg-white/80 backdrop-blur-sm">
      {/* ── Brand ── */}
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-sahara-300 to-sahara-400 flex items-center justify-center">
          <span className="text-white font-bold text-sm">G4</span>
        </div>
        <h1 className="text-lg font-bold text-sahara-700">G4 Detector</h1>
      </div>

      {/* ── Right side indicators ── */}
      <div className="flex items-center gap-3">
        {/* Session activity pill — only when something is happening */}
        {(isUploading || isDetecting) && (
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-sahara-100 border border-sahara-200">
            <div className="w-1.5 h-1.5 rounded-full bg-sahara-400 animate-pulse" />
            <span className="text-xs font-medium text-sahara-600">
              {isDetecting ? "Detecting" : "Uploading…"}
            </span>
          </div>
        )}

        {/* ── Backend health badge — the primary HUD ── */}
        {backendOnline ? (
          <Badge variant="success" id="backend-status-badge">
            <Radio className="w-3 h-3" />
            Backend Online
          </Badge>
        ) : (
          <Badge variant="error" id="backend-status-badge">
            <AlertTriangle className="w-3 h-3" />
            Backend Offline
          </Badge>
        )}
      </div>
    </header>
  );
}

