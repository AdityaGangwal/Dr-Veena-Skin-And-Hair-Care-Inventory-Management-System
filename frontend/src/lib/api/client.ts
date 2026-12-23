/**
 * Central HTTP client for Veena Business OS.
 */

const API_BASE_URL = "/api/v1";
const DEFAULT_TIMEOUT = 5000;

const MAX_TIMEOUT = 60000;

// --------------------------------------------------
// API errors
// --------------------------------------------------

export class ApiError extends Error {
  public readonly status: number;
  public readonly retryAfter: number | null;

  constructor(
    message: string,
    status: number,
    retryAfter: number | null = null,
  ) {
    super(message);

    this.name = "ApiError";
    this.status = status;
    this.retryAfter = retryAfter;
  }
}

// --------------------------------------------------
// Request options
// --------------------------------------------------

export interface ApiRequestOptions extends RequestInit {
  timeoutMs?: number;
  csrfToken?: string;
}

// --------------------------------------------------
// Retry-After handling
// --------------------------------------------------

function parseRetryAfter(
  value: string | null,
): number | null {
  if (!value) {
    return null;
  }

  if (/^\d+$/.test(value)) {
    const seconds = Number(value);

    return Number.isSafeInteger(seconds)
      ? seconds
      : null;
  }

  const timestamp = Date.parse(value);

  if (!Number.isFinite(timestamp)) {
    return null;
  }

  return Math.max(
    0,
    Math.ceil((timestamp - Date.now()) / 1000),
  );
}

// --------------------------------------------------
// Error messages
// --------------------------------------------------

function getErrorMessage(status: number): string {
  switch (status) {
    case 400:
      return "Invalid request.";

    case 401:
      return "Authentication required.";

    case 403:
      return "Access denied.";

    case 404:
      return "Requested resource not found.";

    case 409:
      return "The request conflicts with existing data.";

    case 422:
      return "Invalid request data.";

    case 429:
      return "Too many requests. Please try again later.";

    case 500:
    case 502:
    case 503:
    case 504:
      return "Service temporarily unavailable.";

    default:
      return "An unexpected API error occurred.";
  }
}

// --------------------------------------------------
// HTTP client
// --------------------------------------------------

export async function apiRequest(
  endpoint: string,
  options: ApiRequestOptions = {},
): Promise<unknown> {
  const {
    timeoutMs = DEFAULT_TIMEOUT,
    csrfToken,
    signal,
    headers: customHeaders,
    ...requestOptions
  } = options;

  if (
    !endpoint.startsWith("/") ||
    endpoint.startsWith("//") ||
    endpoint.includes("\\") ||
    endpoint.includes("#")
  ) {
    throw new Error("Invalid API endpoint.");
  }

  const url = new URL(
    `${API_BASE_URL}${endpoint}`,
    window.location.origin,
  );

  if (
    url.origin !== window.location.origin ||
    !url.pathname.startsWith(`${API_BASE_URL}/`)
  ) {
    throw new Error("Invalid API destination.");
  }

  if (
    !Number.isInteger(timeoutMs) ||
    timeoutMs <= 0 ||
    timeoutMs > MAX_TIMEOUT
  ) {
    throw new Error("Invalid request timeout.");
  }

  const headers = new Headers(customHeaders);

  headers.set("Accept", "application/json");

  // CSRF tokens must be provided explicitly.
  headers.delete("X-CSRF-Token");

  if (csrfToken !== undefined) {
    if (!/^[A-Za-z0-9_-]{43}$/.test(csrfToken)) {
      throw new Error("Invalid CSRF token.");
    }

    headers.set("X-CSRF-Token", csrfToken);
  }

  const timeoutSignal =
    AbortSignal.timeout(timeoutMs);

  const combinedSignal = signal
    ? AbortSignal.any([signal, timeoutSignal])
    : timeoutSignal;

  try {
    const response = await fetch(url, {
      ...requestOptions,
      headers,
      signal: combinedSignal,
      credentials: "same-origin",
      mode: "same-origin",
      cache: "no-store",
      redirect: "error",
    });

    if (!response.ok) {
      throw new ApiError(
        getErrorMessage(response.status),
        response.status,
        parseRetryAfter(
          response.headers.get("Retry-After"),
        ),
      );
    }

    if (response.status === 204) {
      return null;
    }

    const contentType =
      response.headers.get("Content-Type") ?? "";

    if (
      !contentType.toLowerCase()
        .includes("application/json")
    ) {
      throw new Error("Invalid API response format.");
    }

    return await response.json();
  } catch (error) {
    if (signal?.aborted) {
      throw error;
    }

    if (timeoutSignal.aborted) {
      throw new Error("The request timed out.");
    }

    if (error instanceof ApiError) {
      throw error;
    }

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the backend.",
      );
    }

    if (error instanceof SyntaxError) {
      throw new Error("Invalid API response.");
    }

    throw error;
  }
}