const API_BASE_URL = "/api/v1";
const DEFAULT_TIMEOUT = 5000;

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export async function apiRequest(
  endpoint: string,
  options: RequestInit = {},
  timeout: number = DEFAULT_TIMEOUT
): Promise<unknown> {
  const headers = new Headers(options.headers);

  headers.set("Accept", "application/json");

  const timeoutSignal = AbortSignal.timeout(timeout);

  const signal = options.signal
    ? AbortSignal.any([options.signal, timeoutSignal])
    : timeoutSignal;

  try {
    const response = await fetch(
      `${API_BASE_URL}${endpoint}`,
      {
        ...options,
        headers,
        signal,
        cache: "no-store",
      }
    );

    if (!response.ok) {
      throw new ApiError(
        `API request failed with status ${response.status}`,
        response.status
      );
    }

    return await response.json();

  } catch (error) {
    if (signal.aborted && signal.reason?.name === "TimeoutError") {
      throw new Error("API request timed out");
    }

    throw error;
  }
}