import { useStore } from "../store";
import { TrackItem } from "./TrackItem";

export function TrackList() {
  const tracks = useStore((s) => s.tracks);

  return (
    <div className="space-y-2 p-4 bg-white rounded-xl border border-sahara-200">
      <h3 className="text-sm font-semibold text-sahara-700">
        Tracks ({tracks.length})
      </h3>
      <div className="max-h-48 overflow-y-auto space-y-0.5">
        {tracks.length === 0 ? (
          <p className="text-xs text-sahara-600 py-2 text-center">
            No objects detected
          </p>
        ) : (
          tracks.map((t) => <TrackItem key={t.track_id} track={t} />)
        )}
      </div>
    </div>
  );
}
