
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
  TEST_CSRF_TOKEN,
} from "../../fixtures/auth";

// --------------------------------------------------
// Mock infrastructure
// --------------------------------------------------

const mockFetch = vi.fn<typeof fetch>();

beforeEach(() => {
  mockFetch.mockReset();

  vi.stubGlobal("fetch", mockFetch);
});

function jsonResponse(
  body: unknown,
  status = 200,
  headers: HeadersInit = {},
): Response {
  const responseHeaders = new Headers(headers);

  responseHeaders.set(
    "Content-Type",
    "application/json",
  );

  return new Response(
    JSON.stringify(body),
    {
      status,
      headers: responseHeaders,
    },
  );
}

function getRequestOptions(): RequestInit {
  expect(mockFetch).toHaveBeenCalledTimes(1);

  return mockFetch.mock.calls[0][1] ?? {};
}

// --------------------------------------------------
// ApiError
// --------------------------------------------------

describe("ApiError", () => {
  it("stores HTTP error information", () => {
    const error = new ApiError(
      "Too many requests.",
      429,
      60,
    );

    expect(error).toBeInstanceOf(Error);
    expect(error.name).toBe("ApiError");
    expect(error.message).toBe(
      "Too many requests.",
    );
    expect(error.status).toBe(429);
    expect(error.retryAfter).toBe(60);
  });

  it("defaults Retry-After to null", () => {
    const error = new ApiError(
      "Unauthorized.",
      401,
    );

    expect(error.retryAfter).toBeNull();
  });
});

// --------------------------------------------------
// Successful responses
// --------------------------------------------------

describe("Successful API requests", () => {
  it("returns a parsed JSON response", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({
        status: "healthy",
      }),
    );

    await expect(
      apiRequest("/health"),
    ).resolves.toEqual({
      status: "healthy",
    });
  });

  it("constructs the correct API URL", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/auth/me");

    const [url] = mockFetch.mock.calls[0];

    expect(String(url)).toBe(
      "http://localhost:3000/api/v1/auth/me",
    );
  });

  it("preserves query parameters", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest(
      "/products?page=2&limit=10",
    );

    const [url] = mockFetch.mock.calls[0];

    expect(String(url)).toBe(
      "http://localhost:3000/api/v1/products?page=2&limit=10",
    );
  });

  it("returns null for HTTP 204", async () => {
    mockFetch.mockResolvedValue(
      new Response(null, {
        status: 204,
      }),
    );

    await expect(
      apiRequest("/test"),
    ).resolves.toBeNull();
  });

  it("supports JSON content-type parameters", async () => {
    mockFetch.mockResolvedValue(
      new Response('{"success":true}', {
        headers: {
          "Content-Type":
            "application/json; charset=utf-8",
        },
      }),
    );

    await expect(
      apiRequest("/test"),
    ).resolves.toEqual({
      success: true,
    });
  });
});

// --------------------------------------------------
// Request configuration
// --------------------------------------------------

describe("Request configuration", () => {
  it("sets the expected security options", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/health");

    const options = getRequestOptions();

    expect(options.credentials).toBe(
      "same-origin",
    );

    expect(options.mode).toBe(
      "same-origin",
    );

    expect(options.cache).toBe(
      "no-store",
    );

    expect(options.redirect).toBe(
      "error",
    );

    expect(options.signal).toBeDefined();
  });

  it("sets the JSON Accept header", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/health");

    const headers = new Headers(
      getRequestOptions().headers,
    );

    expect(headers.get("Accept")).toBe(
      "application/json",
    );
  });

  it("preserves request method and body", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    const body = JSON.stringify({
      name: "Synthetic Product",
    });

    await apiRequest("/products", {
      method: "POST",
      body,
      headers: {
        "Content-Type": "application/json",
      },
    });

    const options = getRequestOptions();

    expect(options.method).toBe("POST");
    expect(options.body).toBe(body);

    expect(
      new Headers(options.headers)
        .get("Content-Type"),
    ).toBe("application/json");
  });

  it("preserves custom headers", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/test", {
      headers: {
        "X-Test-Header": "test-value",
      },
    });

    expect(
      new Headers(
        getRequestOptions().headers,
      ).get("X-Test-Header"),
    ).toBe("test-value");
  });

  it("prevents overriding security options", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/test", {
      credentials: "omit",
      mode: "cors",
      cache: "force-cache",
      redirect: "follow",
    });

    const options = getRequestOptions();

    expect(options.credentials).toBe(
      "same-origin",
    );

    expect(options.mode).toBe(
      "same-origin",
    );

    expect(options.cache).toBe(
      "no-store",
    );

    expect(options.redirect).toBe(
      "error",
    );
  });
});

// --------------------------------------------------
// Endpoint security
// --------------------------------------------------

describe("Endpoint security", () => {
  it.each([
    "",
    "auth/me",
    "https://example.com/auth",
    "//example.com/auth",
    "/auth\\me",
    "/auth/me#fragment",
  ])("rejects invalid endpoint %j", async (endpoint) => {
    await expect(
      apiRequest(endpoint),
    ).rejects.toThrow(
      "Invalid API endpoint.",
    );

    expect(mockFetch).not.toHaveBeenCalled();
  });

  it.each([
    "/../private",
    "/../../private",
    "/%2e%2e/private",
  ])("rejects paths escaping the API prefix %j", async (endpoint) => {
    await expect(
      apiRequest(endpoint),
    ).rejects.toThrow(
      "Invalid API destination.",
    );

    expect(mockFetch).not.toHaveBeenCalled();
  });
});

// --------------------------------------------------
// CSRF handling
// --------------------------------------------------

describe("CSRF protection", () => {
  it("includes an explicitly supplied CSRF token", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/auth/logout", {
      method: "POST",
      csrfToken: TEST_CSRF_TOKEN,
    });

    const headers = new Headers(
      getRequestOptions().headers,
    );

    expect(
      headers.get("X-CSRF-Token"),
    ).toBe(TEST_CSRF_TOKEN);
  });

  it("does not include a token by default", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/auth/me");

    const headers = new Headers(
      getRequestOptions().headers,
    );

    expect(
      headers.has("X-CSRF-Token"),
    ).toBe(false);
  });

  it("removes manually supplied CSRF headers", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/test", {
      headers: {
        "X-CSRF-Token": TEST_CSRF_TOKEN,
      },
    });

    expect(
      new Headers(
        getRequestOptions().headers,
      ).has("X-CSRF-Token"),
    ).toBe(false);
  });

  it("prioritizes the explicit CSRF option", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/test", {
      headers: {
        "X-CSRF-Token": "B".repeat(43),
      },
      csrfToken: TEST_CSRF_TOKEN,
    });

    expect(
      new Headers(
        getRequestOptions().headers,
      ).get("X-CSRF-Token"),
    ).toBe(TEST_CSRF_TOKEN);
  });

  it.each([
    "",
    "invalid",
    "A".repeat(42),
    "A".repeat(44),
    "A".repeat(42) + "=",
    "A".repeat(42) + "/",
  ])("rejects malformed CSRF tokens", async (token) => {
    await expect(
      apiRequest("/auth/logout", {
        method: "POST",
        csrfToken: token,
      }),
    ).rejects.toThrow(
      "Invalid CSRF token.",
    );

    expect(mockFetch).not.toHaveBeenCalled();
  });
});

// --------------------------------------------------
// HTTP errors
// --------------------------------------------------

describe("HTTP error handling", () => {
  it.each([
    [400, "Invalid request."],
    [401, "Authentication required."],
    [403, "Access denied."],
    [404, "Requested resource not found."],
    [409, "The request conflicts with existing data."],
    [422, "Invalid request data."],
    [429, "Too many requests. Please try again later."],
    [500, "Service temporarily unavailable."],
    [502, "Service temporarily unavailable."],
    [503, "Service temporarily unavailable."],
    [504, "Service temporarily unavailable."],
    [418, "An unexpected API error occurred."],
  ] as const)(
    "handles HTTP %i",
    async (status, message) => {
      mockFetch.mockResolvedValue(
        jsonResponse(
          { detail: "Internal backend detail" },
          status,
        ),
      );

      await expect(
        apiRequest("/test"),
      ).rejects.toMatchObject({
        name: "ApiError",
        status,
        message,
        retryAfter: null,
      });

      expect(mockFetch).toHaveBeenCalledTimes(1);
    },
  );

  it("does not expose raw backend error details", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse(
        {
          detail: "Sensitive internal information",
        },
        500,
      ),
    );

    await expect(
      apiRequest("/test"),
    ).rejects.toThrow(
      "Service temporarily unavailable.",
    );
  });
});

// --------------------------------------------------
// Retry-After handling
// --------------------------------------------------

describe("Retry-After handling", () => {
  it.each([
    ["60", 60],
    ["0", 0],
    ["900", 900],
    ["invalid", null],
    ["999999999999999999999", null],
  ] as const)(
    "parses Retry-After %s",
    async (header, expected) => {
      mockFetch.mockResolvedValue(
        jsonResponse({}, 429, {
          "Retry-After": header,
        }),
      );

      await expect(
        apiRequest("/auth/login"),
      ).rejects.toMatchObject({
        status: 429,
        retryAfter: expected,
      });
    },
  );

  it("parses a future HTTP date", async () => {
    const now = Date.parse(
      "2026-01-01T09:00:00Z",
    );

    vi.spyOn(Date, "now")
      .mockReturnValue(now);

    const retryDate = new Date(
      now + 60000,
    ).toUTCString();

    mockFetch.mockResolvedValue(
      jsonResponse({}, 429, {
        "Retry-After": retryDate,
      }),
    );

    await expect(
      apiRequest("/auth/login"),
    ).rejects.toMatchObject({
      status: 429,
      retryAfter: 60,
    });
  });

  it("returns zero for a past HTTP date", async () => {
    const now = Date.parse(
      "2026-01-01T09:00:00Z",
    );

    vi.spyOn(Date, "now")
      .mockReturnValue(now);

    mockFetch.mockResolvedValue(
      jsonResponse({}, 429, {
        "Retry-After": new Date(
          now - 60000,
        ).toUTCString(),
      }),
    );

    await expect(
      apiRequest("/auth/login"),
    ).rejects.toMatchObject({
      status: 429,
      retryAfter: 0,
    });
  });

  it("preserves Retry-After on service errors", async () => {
    mockFetch.mockResolvedValue(
      jsonResponse({}, 503, {
        "Retry-After": "3",
      }),
    );

    await expect(
      apiRequest("/test"),
    ).rejects.toMatchObject({
      status: 503,
      retryAfter: 3,
    });
  });
});

// --------------------------------------------------
// Response validation
// --------------------------------------------------

describe("Response format handling", () => {
  it("rejects non-JSON responses", async () => {
    mockFetch.mockResolvedValue(
      new Response("<html>Error</html>", {
        headers: {
          "Content-Type": "text/html",
        },
      }),
    );

    await expect(
      apiRequest("/test"),
    ).rejects.toThrow(
      "Invalid API response format.",
    );
  });

  it("rejects missing content-type", async () => {
    mockFetch.mockResolvedValue(
      new Response(null, {
        status: 200,
      }),
    );

    await expect(
      apiRequest("/test"),
    ).rejects.toThrow(
      "Invalid API response format.",
    );
  });

  it("rejects malformed JSON", async () => {
    mockFetch.mockResolvedValue(
      new Response("{invalid-json", {
        headers: {
          "Content-Type": "application/json",
        },
      }),
    );

    await expect(
      apiRequest("/test"),
    ).rejects.toThrow(
      "Invalid API response.",
    );
  });
});

// --------------------------------------------------
// Network errors
// --------------------------------------------------

describe("Network error handling", () => {
  it("handles network failures", async () => {
    mockFetch.mockRejectedValue(
      new TypeError("Failed to fetch"),
    );

    await expect(
      apiRequest("/health"),
    ).rejects.toThrow(
      "Unable to connect to the backend.",
    );

    expect(mockFetch).toHaveBeenCalledTimes(1);
  });

  it("preserves unexpected errors", async () => {
    const error = new Error(
      "Unexpected test error",
    );

    mockFetch.mockRejectedValue(error);

    await expect(
      apiRequest("/test"),
    ).rejects.toBe(error);
  });

  it("does not retry failed mutations", async () => {
    mockFetch.mockRejectedValue(
      new TypeError("Network failure"),
    );

    await expect(
      apiRequest("/auth/logout", {
        method: "POST",
        csrfToken: TEST_CSRF_TOKEN,
      }),
    ).rejects.toThrow();

    expect(mockFetch).toHaveBeenCalledTimes(1);
  });
});

// --------------------------------------------------
// Timeout validation
// --------------------------------------------------

describe("Request timeout handling", () => {
  it.each([
    0,
    -1,
    60001,
    1.5,
    NaN,
    Infinity,
  ])("rejects invalid timeout %s", async (timeoutMs) => {
    await expect(
      apiRequest("/test", {
        timeoutMs,
      }),
    ).rejects.toThrow(
      "Invalid request timeout.",
    );

    expect(mockFetch).not.toHaveBeenCalled();
  });

  it("uses the default five-second timeout", async () => {
    const timeoutSpy = vi.spyOn(
      AbortSignal,
      "timeout",
    );

    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/health");

    expect(timeoutSpy)
      .toHaveBeenCalledWith(5000);
  });

  it("supports a custom timeout", async () => {
    const timeoutSpy = vi.spyOn(
      AbortSignal,
      "timeout",
    );

    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/auth/login", {
      timeoutMs: 30000,
    });

    expect(timeoutSpy)
      .toHaveBeenCalledWith(30000);
  });

  it("handles a timed-out request", async () => {
    const timeoutController =
      new AbortController();

    vi.spyOn(
      AbortSignal,
      "timeout",
    ).mockReturnValue(
      timeoutController.signal,
    );

    mockFetch.mockImplementation(
      async () => {
        timeoutController.abort();

        throw new DOMException(
          "Request timed out",
          "TimeoutError",
        );
      },
    );

    await expect(
      apiRequest("/test"),
    ).rejects.toThrow(
      "The request timed out.",
    );
  });
});

// --------------------------------------------------
// Request cancellation
// --------------------------------------------------

describe("Request cancellation", () => {
  it("combines the caller and timeout signals", async () => {
    const controller =
      new AbortController();

    mockFetch.mockResolvedValue(
      jsonResponse({}),
    );

    await apiRequest("/test", {
      signal: controller.signal,
    });

    const requestSignal =
      getRequestOptions().signal;

    expect(requestSignal).toBeDefined();

    expect(requestSignal?.aborted)
      .toBe(false);

    controller.abort();

    expect(requestSignal?.aborted)
      .toBe(true);
  });

  it("preserves caller cancellation errors", async () => {
    const controller =
      new AbortController();

    const abortError = new DOMException(
      "Request aborted",
      "AbortError",
    );

    mockFetch.mockImplementation(
      async () => {
        controller.abort();

        throw abortError;
      },
    );

    await expect(
      apiRequest("/test", {
        signal: controller.signal,
      }),
    ).rejects.toBe(abortError);
  });

  it("supports an already-aborted signal", async () => {
    const controller =
      new AbortController();

    controller.abort();

    mockFetch.mockImplementation(
      async (_url, options) => {
        options?.signal?.throwIfAborted();

        return jsonResponse({});
      },
    );

    await expect(
      apiRequest("/test", {
        signal: controller.signal,
      }),
    ).rejects.toMatchObject({
      name: "AbortError",
    });
  });
});
