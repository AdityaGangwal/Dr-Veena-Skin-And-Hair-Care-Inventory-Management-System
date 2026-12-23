
import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

import {
  apiRequest,
  ApiError,
} from "@/lib/api/client";

import {
  getBackendHealth,
} from "@/lib/api/health";

import type {
  HealthResponse,
} from "@/types/api";

// --------------------------------------------------
// Mock HTTP client
// --------------------------------------------------

vi.mock("@/lib/api/client", async (importOriginal) => {
  const actual = await importOriginal<
    typeof import("@/lib/api/client")
  >();

  return {
    ...actual,
    apiRequest: vi.fn(),
  };
});

const mockApiRequest = vi.mocked(apiRequest);

// --------------------------------------------------
// Synthetic health response
// --------------------------------------------------

const TEST_HEALTH_RESPONSE: HealthResponse = {
  status: "healthy",
  service: "veena-business-os-backend",
  version: "0.1.0",
};

beforeEach(() => {
  mockApiRequest.mockReset();
});

// --------------------------------------------------
// Successful health requests
// --------------------------------------------------

describe("getBackendHealth", () => {
  it("returns a valid health response", async () => {
    mockApiRequest.mockResolvedValue({
      ...TEST_HEALTH_RESPONSE,
    });

    await expect(
      getBackendHealth(),
    ).resolves.toEqual(
      TEST_HEALTH_RESPONSE,
    );
  });

  it("uses the correct health endpoint", async () => {
    mockApiRequest.mockResolvedValue({
      ...TEST_HEALTH_RESPONSE,
    });

    await getBackendHealth();

    expect(
      mockApiRequest,
    ).toHaveBeenCalledExactlyOnceWith(
      "/health",
      {
        method: "GET",
        signal: undefined,
      },
    );
  });

  it("forwards the cancellation signal", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue({
      ...TEST_HEALTH_RESPONSE,
    });

    await getBackendHealth(
      controller.signal,
    );

    expect(
      mockApiRequest,
    ).toHaveBeenCalledExactlyOnceWith(
      "/health",
      {
        method: "GET",
        signal: controller.signal,
      },
    );
  });

  it("accepts additional response fields", async () => {
    const response = {
      ...TEST_HEALTH_RESPONSE,
      environment: "development",
    };

    mockApiRequest.mockResolvedValue(
      response,
    );

    await expect(
      getBackendHealth(),
    ).resolves.toEqual(response);
  });

  it("preserves a degraded service status", async () => {
    const response = {
      ...TEST_HEALTH_RESPONSE,
      status: "degraded",
    };

    mockApiRequest.mockResolvedValue(
      response,
    );

    await expect(
      getBackendHealth(),
    ).resolves.toEqual(response);
  });
});

// --------------------------------------------------
// Malformed response validation
// --------------------------------------------------

describe("Health response validation", () => {
  it.each([
    null,
    undefined,
    "healthy",
    123,
    true,
    [],
    {},
  ])("rejects invalid response %j", async (data) => {
    mockApiRequest.mockResolvedValue(data);

    await expect(
      getBackendHealth(),
    ).rejects.toThrow(
      "Invalid backend health response",
    );
  });

  it.each([
    {
      service: "veena-business-os-backend",
      version: "0.1.0",
    },
    {
      status: "healthy",
      version: "0.1.0",
    },
    {
      status: "healthy",
      service: "veena-business-os-backend",
    },
  ])("rejects missing required fields %j", async (data) => {
    mockApiRequest.mockResolvedValue(data);

    await expect(
      getBackendHealth(),
    ).rejects.toThrow(
      "Invalid backend health response",
    );
  });

  it.each([
    { status: 123 },
    { status: null },
    { status: true },
    { service: 123 },
    { service: null },
    { service: {} },
    { version: 1 },
    { version: null },
    { version: [] },
  ])("rejects invalid field types %j", async (fields) => {
    mockApiRequest.mockResolvedValue({
      ...TEST_HEALTH_RESPONSE,
      ...fields,
    });

    await expect(
      getBackendHealth(),
    ).rejects.toThrow(
      "Invalid backend health response",
    );
  });
});

// --------------------------------------------------
// Error propagation
// --------------------------------------------------

describe("Health API error handling", () => {
  it("preserves backend service errors", async () => {
    const error = new ApiError(
      "Service temporarily unavailable.",
      503,
      3,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      getBackendHealth(),
    ).rejects.toBe(error);
  });

  it("preserves network errors", async () => {
    const error = new Error(
      "Unable to connect to the backend.",
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      getBackendHealth(),
    ).rejects.toBe(error);
  });

  it("preserves timeout errors", async () => {
    const error = new Error(
      "The request timed out.",
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      getBackendHealth(),
    ).rejects.toBe(error);
  });

  it("preserves cancellation errors", async () => {
    const controller = new AbortController();

    const error = new DOMException(
      "Request aborted",
      "AbortError",
    );

    controller.abort();

    mockApiRequest.mockRejectedValue(error);

    await expect(
      getBackendHealth(controller.signal),
    ).rejects.toBe(error);
  });

  it("does not retry failed health requests", async () => {
    mockApiRequest.mockRejectedValue(
      new Error("Connection failed"),
    );

    await expect(
      getBackendHealth(),
    ).rejects.toThrow();

    expect(
      mockApiRequest,
    ).toHaveBeenCalledTimes(1);
  });

  it("does not expose malformed response data", async () => {
    mockApiRequest.mockResolvedValue({
      status: null,
      internal_details: "Synthetic sensitive data",
    });

    await expect(
      getBackendHealth(),
    ).rejects.toThrow(
      /^Invalid backend health response$/,
    );
  });
});
