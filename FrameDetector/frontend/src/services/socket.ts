/**
 * App-wide singleton DetectionSocket instance.
 * Lives outside any React component so HMR doesn't recreate it on every edit.
 */
import { DetectionSocket } from "./ws";

export const socket = new DetectionSocket();
