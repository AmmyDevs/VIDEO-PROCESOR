import { Radio } from "lucide-react";
import { Badge } from "./ui/Badge";
import { useStore } from "../store";

export function Header() {
  const status = useStore((s) => s.status);

  const isConnected = status === "connected" || status === "detecting";
  const isDetecting = status === "detecting";

  return (
    <header className="flex items-center justify-between px-6 py-3 border-b border-sahara-200 bg-white/80 backdrop-blur-sm">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-sahara-300 to-sahara-400 flex items-center justify-center">
          <span className="text-white font-bold text-sm">G4</span>
        </div>
        <h1 className="text-lg font-bold text-sahara-700">
          G4 Detector
        </h1>
      </div>

      <div className="flex items-center gap-2">
        {isDetecting && (
          <div className="w-2 h-2 rounded-full bg-sahara-400 animate-pulse" />
        )}
        <Badge
          variant={isConnected ? "success" : status === "error" ? "error" : "neutral"}
        >
          <Radio className="w-3 h-3" />
          {isDetecting
            ? "Detecting"
            : isConnected
              ? "Connected"
              : status === "uploading"
                ? "Uploading..."
                : status === "error"
                  ? "Error"
                  : "Offline"}
        </Badge>
      </div>
    </header>
  );
}
