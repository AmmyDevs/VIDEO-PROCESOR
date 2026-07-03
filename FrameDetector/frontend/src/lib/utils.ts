import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

export function getTrackColor(trackId: number): string {
  const colors = [
    "#c2652a", "#2e7d32", "#1565c0", "#6a1b9a", "#e65100",
    "#00838f", "#ad1457", "#4e342e", "#37474f", "#827717",
  ];
  return colors[trackId % colors.length]!;
}

export function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`;
}
