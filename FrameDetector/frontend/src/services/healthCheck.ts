import { useEffect, useRef } from "react";
import { useStore } from "../store";

const POLL_INTERVAL_MS = 3000;
const HEALTH_URL = "/health";

/**
 * Polls GET /health every 3 seconds.
 * Sets store.backendOnline = true on success, false on any failure.
 * Call this ONCE at the root of the app (App.tsx).
 */
export function useHealthCheck(): void {
  const setBackendOnline = useStore((s) => s.setBackendOnline);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const check = async () => {
    try {
      const res = await fetch(HEALTH_URL, {
        // short timeout so we don't wait forever
        signal: AbortSignal.timeout(2500),
      });
      setBackendOnline(res.ok);
    } catch {
      setBackendOnline(false);
    }
  };

  useEffect(() => {
    // Immediate first check
    void check();

    const schedule = () => {
      timerRef.current = setTimeout(async () => {
        await check();
        schedule();
      }, POLL_INTERVAL_MS);
    };
    schedule();

    return () => {
      if (timerRef.current !== null) {
        clearTimeout(timerRef.current);
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
}
