import { apiRequest } from "@/lib/api/client";
import type { HealthResponse } from "@/types/api";

function isHealthResponse(
  data: unknown
): data is HealthResponse {
  return (
    typeof data === "object" &&
    data !== null &&
    "status" in data &&
    typeof data.status === "string" &&
    "service" in data &&
    typeof data.service === "string" &&
    "version" in data &&
    typeof data.version === "string"
  );
}

export async function getBackendHealth(
  signal?: AbortSignal
): Promise<HealthResponse> {
  const data = await apiRequest("/health", {
    method: "GET",
    signal,
  });

  if (!isHealthResponse(data)) {
    throw new Error("Invalid backend health response");
  }

  return data;
}