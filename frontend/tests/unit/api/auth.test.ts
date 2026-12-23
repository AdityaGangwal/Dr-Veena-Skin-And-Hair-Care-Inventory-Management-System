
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
  AuthResponseError,
} from "@/lib/api/auth-validation";

import {
  login,
  getCurrentUser,
  getCsrfToken,
  logout,
  logoutAll,
  getSessions,
  revokeSession,
  changePassword,
  recordActivity,
  isUnauthorizedError,
  isRateLimitError,
  getAuthErrorMessage,
} from "@/lib/api/auth";

import type {
  AuthOperation,
} from "@/lib/api/auth";

import {
  makeUser,
  makeLoginResponse,
  makeCsrfResponse,
  makeSessionList,
  makeMessageResponse,
  TEST_CSRF_TOKEN,
  TEST_SESSION_ID,
} from "../../fixtures/auth";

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

// Synthetic credentials only
const TEST_CREDENTIALS = {
  username: "test_owner",
  password: "SyntheticTestPassword!2026",
};

const TEST_PASSWORD_CHANGE = {
  current_password: "SyntheticTestPassword!2026",
  new_password: "SyntheticNewPassword!2026",
};

beforeEach(() => {
  mockApiRequest.mockReset();
});

// --------------------------------------------------
// Login
// --------------------------------------------------

describe("login", () => {
  it("returns a validated login response", async () => {
    const response = makeLoginResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      login(TEST_CREDENTIALS),
    ).resolves.toEqual(response);
  });

  it("sends credentials to the login endpoint", async () => {
    mockApiRequest.mockResolvedValue(
      makeLoginResponse(),
    );

    await login(TEST_CREDENTIALS);

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/login",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(TEST_CREDENTIALS),
        timeoutMs: 30000,
        signal: undefined,
      },
    );
  });

  it("forwards the cancellation signal", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeLoginResponse(),
    );

    await login(
      TEST_CREDENTIALS,
      controller.signal,
    );

    expect(mockApiRequest).toHaveBeenCalledWith(
      "/auth/login",
      expect.objectContaining({
        signal: controller.signal,
      }),
    );
  });

  it("rejects malformed login responses", async () => {
    mockApiRequest.mockResolvedValue({
      user: null,
    });

    await expect(
      login(TEST_CREDENTIALS),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });

  it("preserves invalid credential errors", async () => {
    const error = new ApiError(
      "Authentication required.",
      401,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      login(TEST_CREDENTIALS),
    ).rejects.toBe(error);
  });

  it("preserves rate-limit information", async () => {
    const error = new ApiError(
      "Too many requests.",
      429,
      900,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      login(TEST_CREDENTIALS),
    ).rejects.toMatchObject({
      status: 429,
      retryAfter: 900,
    });
  });
});

// --------------------------------------------------
// Current user
// --------------------------------------------------

describe("getCurrentUser", () => {
  it("returns the authenticated user", async () => {
    const user = makeUser();

    mockApiRequest.mockResolvedValue(user);

    await expect(
      getCurrentUser(),
    ).resolves.toEqual(user);
  });

  it("uses the current user endpoint", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeUser(),
    );

    await getCurrentUser(controller.signal);

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/me",
      {
        method: "GET",
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it("rejects an inactive user", async () => {
    mockApiRequest.mockResolvedValue(
      makeUser({
        is_active: false,
      }),
    );

    await expect(
      getCurrentUser(),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });

  it("rejects malformed user data", async () => {
    mockApiRequest.mockResolvedValue({});

    await expect(
      getCurrentUser(),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });

  it("preserves expired session errors", async () => {
    const error = new ApiError(
      "Authentication required.",
      401,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      getCurrentUser(),
    ).rejects.toBe(error);
  });
});

// --------------------------------------------------
// CSRF retrieval
// --------------------------------------------------

describe("getCsrfToken", () => {
  it("returns a validated CSRF response", async () => {
    const response = makeCsrfResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      getCsrfToken(),
    ).resolves.toEqual(response);
  });

  it("uses the correct endpoint and signal", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeCsrfResponse(),
    );

    await getCsrfToken(controller.signal);

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/csrf",
      {
        method: "GET",
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it("rejects malformed CSRF tokens", async () => {
    mockApiRequest.mockResolvedValue({
      csrf_token: "invalid",
    });

    await expect(
      getCsrfToken(),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });
});

// --------------------------------------------------
// Logout
// --------------------------------------------------

describe("logout", () => {
  it("returns a validated logout response", async () => {
    const response = makeMessageResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      logout(TEST_CSRF_TOKEN),
    ).resolves.toEqual(response);
  });

  it("sends the CSRF token and cancellation signal", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeMessageResponse(),
    );

    await logout(
      TEST_CSRF_TOKEN,
      controller.signal,
    );

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/logout",
      {
        method: "POST",
        csrfToken: TEST_CSRF_TOKEN,
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it("rejects malformed logout responses", async () => {
    mockApiRequest.mockResolvedValue({});

    await expect(
      logout(TEST_CSRF_TOKEN),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });

  it("preserves CSRF rejection errors", async () => {
    const error = new ApiError(
      "Access denied.",
      403,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      logout(TEST_CSRF_TOKEN),
    ).rejects.toBe(error);
  });
});

// --------------------------------------------------
// Logout all sessions
// --------------------------------------------------

describe("logoutAll", () => {
  it("returns a validated response", async () => {
    const response = makeMessageResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      logoutAll(TEST_CSRF_TOKEN),
    ).resolves.toEqual(response);
  });

  it("uses the logout-all endpoint", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeMessageResponse(),
    );

    await logoutAll(
      TEST_CSRF_TOKEN,
      controller.signal,
    );

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/logout-all",
      {
        method: "POST",
        csrfToken: TEST_CSRF_TOKEN,
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it("rejects malformed responses", async () => {
    mockApiRequest.mockResolvedValue(null);

    await expect(
      logoutAll(TEST_CSRF_TOKEN),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });
});

// --------------------------------------------------
// Session retrieval
// --------------------------------------------------

describe("getSessions", () => {
  it("returns validated active sessions", async () => {
    const response = makeSessionList();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      getSessions(),
    ).resolves.toEqual(response);
  });

  it("uses the session listing endpoint", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeSessionList(),
    );

    await getSessions(controller.signal);

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/sessions",
      {
        method: "GET",
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it("rejects malformed session lists", async () => {
    mockApiRequest.mockResolvedValue({
      sessions: null,
    });

    await expect(
      getSessions(),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });
});

// --------------------------------------------------
// Session revocation
// --------------------------------------------------

describe("revokeSession", () => {
  it("returns a validated revocation response", async () => {
    const response = makeMessageResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      revokeSession(
        TEST_SESSION_ID,
        TEST_CSRF_TOKEN,
      ),
    ).resolves.toEqual(response);
  });

  it("uses DELETE with the correct session ID", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeMessageResponse(),
    );

    await revokeSession(
      TEST_SESSION_ID,
      TEST_CSRF_TOKEN,
      controller.signal,
    );

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      `/auth/sessions/${TEST_SESSION_ID}`,
      {
        method: "DELETE",
        csrfToken: TEST_CSRF_TOKEN,
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it.each([
    "",
    "invalid",
    "../logout-all",
    "../../private",
    "123",
    `${TEST_SESSION_ID}/extra`,
    `${TEST_SESSION_ID}?test=true`,
    `${TEST_SESSION_ID}#fragment`,
  ])("rejects invalid session ID %j", async (id) => {
    await expect(
      revokeSession(
        id,
        TEST_CSRF_TOKEN,
      ),
    ).rejects.toThrow(
      "Invalid session ID.",
    );

    expect(mockApiRequest).not.toHaveBeenCalled();
  });

  it("rejects malformed revocation responses", async () => {
    mockApiRequest.mockResolvedValue({});

    await expect(
      revokeSession(
        TEST_SESSION_ID,
        TEST_CSRF_TOKEN,
      ),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });

  it("preserves session-not-found errors", async () => {
    const error = new ApiError(
      "Requested resource not found.",
      404,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      revokeSession(
        TEST_SESSION_ID,
        TEST_CSRF_TOKEN,
      ),
    ).rejects.toBe(error);
  });
});

// --------------------------------------------------
// Password change
// --------------------------------------------------

describe("changePassword", () => {
  it("returns a validated password change response", async () => {
    const response = makeMessageResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      changePassword(
        TEST_PASSWORD_CHANGE,
        TEST_CSRF_TOKEN,
      ),
    ).resolves.toEqual(response);
  });

  it("sends the expected password change payload", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeMessageResponse(),
    );

    await changePassword(
      TEST_PASSWORD_CHANGE,
      TEST_CSRF_TOKEN,
      controller.signal,
    );

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/change-password",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(
          TEST_PASSWORD_CHANGE,
        ),
        csrfToken: TEST_CSRF_TOKEN,
        timeoutMs: 30000,
        signal: controller.signal,
      },
    );
  });

  it("rejects malformed password change responses", async () => {
    mockApiRequest.mockResolvedValue({});

    await expect(
      changePassword(
        TEST_PASSWORD_CHANGE,
        TEST_CSRF_TOKEN,
      ),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });

  it("preserves incorrect password errors", async () => {
    const error = new ApiError(
      "Invalid request.",
      400,
    );

    mockApiRequest.mockRejectedValue(error);

    await expect(
      changePassword(
        TEST_PASSWORD_CHANGE,
        TEST_CSRF_TOKEN,
      ),
    ).rejects.toBe(error);
  });
});

// --------------------------------------------------
// Activity tracking
// --------------------------------------------------

describe("recordActivity", () => {
  it("returns a validated activity response", async () => {
    const response = makeMessageResponse();

    mockApiRequest.mockResolvedValue(response);

    await expect(
      recordActivity(TEST_CSRF_TOKEN),
    ).resolves.toEqual(response);
  });

  it("uses the activity endpoint", async () => {
    const controller = new AbortController();

    mockApiRequest.mockResolvedValue(
      makeMessageResponse(),
    );

    await recordActivity(
      TEST_CSRF_TOKEN,
      controller.signal,
    );

    expect(mockApiRequest).toHaveBeenCalledExactlyOnceWith(
      "/auth/activity",
      {
        method: "POST",
        csrfToken: TEST_CSRF_TOKEN,
        timeoutMs: 15000,
        signal: controller.signal,
      },
    );
  });

  it("rejects malformed activity responses", async () => {
    mockApiRequest.mockResolvedValue({});

    await expect(
      recordActivity(TEST_CSRF_TOKEN),
    ).rejects.toBeInstanceOf(
      AuthResponseError,
    );
  });
});

// --------------------------------------------------
// Error classification
// --------------------------------------------------

describe("isUnauthorizedError", () => {
  it("recognizes HTTP 401", () => {
    expect(
      isUnauthorizedError(
        new ApiError("Unauthorized", 401),
      ),
    ).toBe(true);
  });

  it("rejects other HTTP statuses", () => {
    expect(
      isUnauthorizedError(
        new ApiError("Forbidden", 403),
      ),
    ).toBe(false);
  });

  it("rejects non-API errors", () => {
    expect(
      isUnauthorizedError(new Error()),
    ).toBe(false);

    expect(
      isUnauthorizedError(null),
    ).toBe(false);
  });
});

describe("isRateLimitError", () => {
  it("recognizes HTTP 429", () => {
    const error = new ApiError(
      "Rate limited",
      429,
      60,
    );

    expect(isRateLimitError(error)).toBe(true);
  });

  it("rejects other HTTP statuses", () => {
    expect(
      isRateLimitError(
        new ApiError("Unavailable", 503),
      ),
    ).toBe(false);
  });

  it("rejects non-API errors", () => {
    expect(
      isRateLimitError(new Error()),
    ).toBe(false);

    expect(
      isRateLimitError(undefined),
    ).toBe(false);
  });
});

// --------------------------------------------------
// User-facing error messages
// --------------------------------------------------

describe("getAuthErrorMessage", () => {
  const cases: [
    number,
    AuthOperation,
    string,
  ][] = [
    [
      400,
      "change-password",
      "Current password is incorrect.",
    ],
    [
      400,
      "login",
      "Invalid authentication request.",
    ],
    [
      401,
      "login",
      "Invalid username or password.",
    ],
    [
      401,
      "restore-session",
      "Your session is no longer valid. Please sign in again.",
    ],
    [
      403,
      "logout",
      "Security validation failed. Refresh the page and try again.",
    ],
    [
      404,
      "revoke-session",
      "Session not found or already removed.",
    ],
    [
      404,
      "get-sessions",
      "Requested resource not found.",
    ],
    [
      422,
      "login",
      "Please check the information you entered.",
    ],
    [
      429,
      "login",
      "Too many attempts. Please try again later.",
    ],
    [
      500,
      "login",
      "Authentication service temporarily unavailable.",
    ],
    [
      502,
      "login",
      "Authentication service temporarily unavailable.",
    ],
    [
      503,
      "login",
      "Authentication service temporarily unavailable.",
    ],
    [
      504,
      "login",
      "Authentication service temporarily unavailable.",
    ],
    [
      418,
      "login",
      "Unable to complete the authentication request.",
    ],
  ];

  it.each(cases)(
    "maps HTTP %i during %s",
    (status, operation, expected) => {
      const error = new ApiError(
        "Sensitive internal detail",
        status,
      );

      expect(
        getAuthErrorMessage(
          error,
          operation,
        ),
      ).toBe(expected);
    },
  );

  it("handles network errors safely", () => {
    expect(
      getAuthErrorMessage(
        new TypeError("Failed to fetch"),
        "login",
      ),
    ).toBe(
      "Unable to complete the request. Please check your connection and try again.",
    );
  });

  it("handles malformed response errors safely", () => {
    expect(
      getAuthErrorMessage(
        new AuthResponseError(),
        "restore-session",
      ),
    ).toBe(
      "Unable to complete the request. Please check your connection and try again.",
    );
  });

  it("handles unknown error values", () => {
    expect(
      getAuthErrorMessage(
        null,
        "login",
      ),
    ).toBe(
      "Unable to complete the request. Please check your connection and try again.",
    );
  });

  it("does not expose internal backend details", () => {
    const error = new ApiError(
      "Sensitive database connection information",
      500,
    );

    expect(
      getAuthErrorMessage(error, "login"),
    ).not.toContain(error.message);
  });
});
