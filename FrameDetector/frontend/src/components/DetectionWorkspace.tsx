import { CanvasPanel } from "./CanvasPanel";
import { ControlsPanel } from "./ControlsPanel";
import { StatsPanel } from "./StatsPanel";
import { TrackList } from "./TrackList";

export function DetectionWorkspace() {
  return (
    <div className="flex-1 flex flex-col lg:flex-row gap-4 p-4 min-h-0">
      <div className="flex-1 relative min-h-[300px]">
        <CanvasPanel />
      </div>
      <aside className="w-full lg:w-72 shrink-0 space-y-4 overflow-y-auto">
        <ControlsPanel />
        <StatsPanel />
        <TrackList />
      </aside>
    </div>
  );
}
