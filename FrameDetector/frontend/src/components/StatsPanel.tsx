import { Zap, Box, Tag, Clock } from "lucide-react";
import { useStore } from "../store";
import { useEffect, useState } from "react";
import { formatTime } from "../lib/utils";

export function StatsPanel() {
  const fps = useStore((s) => s.fps);
  const objectCount = useStore((s) => s.objectCount);
  const tracks = useStore((s) => s.tracks);
  const status = useStore((s) => s.status);
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    if (status !== "detecting") {
      setElapsed(0);
      return;
    }
    const start = Date.now();
    const interval = setInterval(() => {
      setElapsed((Date.now() - start) / 1000);
    }, 1000);
    return () => clearInterval(interval);
  }, [status]);

  const fpsColor =
    fps >= 10 ? "text-green-600" : fps >= 5 ? "text-amber-600" : "text-red-600";

  return (
    <div className="space-y-3 p-4 bg-white rounded-xl border border-sahara-200">
      <h3 className="text-sm font-semibold text-sahara-700">Stats</h3>

      <div className="grid grid-cols-2 gap-3">
        <StatCard
          icon={<Zap className="w-4 h-4" />}
          label="FPS"
          value={fps.toFixed(1)}
          valueClass={fpsColor}
        />
        <StatCard
          icon={<Box className="w-4 h-4" />}
          label="Objects"
          value={String(objectCount)}
        />
        <StatCard
          icon={<Tag className="w-4 h-4" />}
          label="Tracks"
          value={String(tracks.length)}
        />
        <StatCard
          icon={<Clock className="w-4 h-4" />}
          label="Time"
          value={formatTime(elapsed)}
        />
      </div>
    </div>
  );
}

function StatCard({
  icon,
  label,
  value,
  valueClass,
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
  valueClass?: string;
}) {
  return (
    <div className="flex items-center gap-2 p-2 rounded-lg bg-sahara-50">
      <div className="text-sahara-600">{icon}</div>
      <div>
        <p className="text-[10px] text-sahara-600 leading-none">{label}</p>
        <p className={`text-sm font-bold font-mono leading-tight ${valueClass ?? "text-sahara-700"}`}>
          {value}
        </p>
      </div>
    </div>
  );
}
