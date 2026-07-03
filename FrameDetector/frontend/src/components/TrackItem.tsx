import { getTrackColor } from "../lib/utils";
import type { Track } from "../types";

interface TrackItemProps {
  track: Track;
}

export function TrackItem({ track }: TrackItemProps) {
  const color = getTrackColor(track.track_id);

  return (
    <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-sahara-50 transition-colors">
      <div
        className="w-2.5 h-2.5 rounded-full shrink-0"
        style={{ backgroundColor: color }}
      />
      <span className="text-xs font-mono text-sahara-600 w-6">
        #{track.track_id}
      </span>
      <span className="text-xs text-sahara-700 flex-1 truncate">
        {track.class}
      </span>
      <div className="w-16 h-1.5 bg-sahara-200 rounded-full overflow-hidden">
        <div
          className="h-full rounded-full transition-all"
          style={{
            width: `${track.confidence * 100}%`,
            backgroundColor: color,
          }}
        />
      </div>
      <span className="text-[10px] font-mono text-sahara-600 w-8 text-right">
        {(track.confidence * 100).toFixed(0)}%
      </span>
    </div>
  );
}
