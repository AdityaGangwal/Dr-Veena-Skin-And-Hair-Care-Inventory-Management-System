"use client";

import { useEffect, useState } from "react";
import { getBackendHealth } from "@/lib/api/health";
import type { HealthResponse } from "@/types/api";

type ConnectionState =
  | "loading"
  | "connected"
  | "error";

export default function BackendStatus() {
  const [state, setState] =
    useState<ConnectionState>("loading");

  const [health, setHealth] =
    useState<HealthResponse | null>(null);

  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();

    async function checkHealth() {
      try {
        const data = await getBackendHealth(
          controller.signal
        );

        if (controller.signal.aborted) return;

        if (data.status !== "healthy") {
          throw new Error("Backend is unhealthy");
        }

        setHealth(data);
        setState("connected");
      } catch {
        if (controller.signal.aborted) return;

        setHealth(null);
        setState("error");
      }
    }

    void checkHealth();

    return () => controller.abort();
  }, [attempt]);

  function retryConnection() {
    setState("loading");
    setHealth(null);
    setAttempt((previous) => previous + 1);
  }

  return (
    <div
      className="mt-8 flex flex-col items-center gap-3"
      aria-live="polite"
    >
      {state === "loading" && (
        <div className="inline-flex items-center gap-2 rounded-full bg-amber-50 px-4 py-2 text-sm text-amber-800">
          <span className="h-2 w-2 animate-pulse rounded-full bg-amber-500" />
          Connecting to backend...
        </div>
      )}

      {state === "connected" && (
        <>
          <div className="inline-flex items-center gap-2 rounded-full bg-[#EDF1EB] px-4 py-2 text-sm text-[#173D32]">
            <span className="h-2 w-2 rounded-full bg-green-600" />
            Backend connected
          </div>

          <p className="text-xs text-[#66736B]">
            API version: {health?.version}
          </p>
        </>
      )}

      {state === "error" && (
        <>
          <div className="inline-flex items-center gap-2 rounded-full bg-red-50 px-4 py-2 text-sm text-red-700">
            <span className="h-2 w-2 rounded-full bg-red-600" />
            Backend unavailable
          </div>

          <button
            type="button"
            onClick={retryConnection}
            className="rounded-lg bg-[#173D32] px-4 py-2 text-sm font-medium text-white hover:opacity-90"
          >
            Retry connection
          </button>
        </>
      )}
    </div>
  );
}