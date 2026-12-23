
import {
  describe,
  it,
  expect,
} from "vitest";

import {
  AuthResponseError,
  isRoleCode,
  isRole,
  isUser,
  isLoginResponse,
  isCsrfResponse,
  isUserSession,
  isSessionListResponse,
  isMessageResponse,
  parseUser,
  parseLoginResponse,
  parseCsrfResponse,
  parseSessionListResponse,
  parseMessageResponse,
} from "@/lib/api/auth-validation";

import {
  makeRole,
  makeUser,
  makeLoginResponse,
  makeCsrfResponse,
  makeSession,
  makeSessionList,
  makeMessageResponse,
  TEST_CSRF_TOKEN,
  TEST_SECOND_SESSION_ID,
} from "../../fixtures/auth";

// --------------------------------------------------
// Role code validation
// --------------------------------------------------

describe("isRoleCode", () => {
  it.each([
    "OWNER",
    "MANAGER",
    "INVENTORY_STAFF",
    "SALES_STAFF",
    "ACCOUNTANT",
    "VIEWER",
  ])("accepts supported role %s", (role) => {
    expect(isRoleCode(role)).toBe(true);
  });

  it.each([
    "ADMIN",
    "owner",
    "",
    null,
    undefined,
    123,
    {},
  ])("rejects unsupported role %j", (role) => {
    expect(isRoleCode(role)).toBe(false);
  });
});

// --------------------------------------------------
// Role validation
// --------------------------------------------------

describe("isRole", () => {
  it("accepts a valid role", () => {
    expect(isRole(makeRole())).toBe(true);
  });

  it.each([
    null,
    undefined,
    [],
    "OWNER",
    123,
  ])("rejects non-object role %j", (value) => {
    expect(isRole(value)).toBe(false);
  });

  it.each([
    { id: "invalid" },
    { id: null },
    { code: "ADMIN" },
    { name: "" },
    { name: "   " },
    { name: 123 },
    { name: "A".repeat(101) },
  ])("rejects invalid role fields %j", (fields) => {
    expect(
      isRole({
        ...makeRole(),
        ...fields,
      }),
    ).toBe(false);
  });

  it("accepts maximum role name length", () => {
    expect(
      isRole(makeRole({
        name: "A".repeat(100),
      })),
    ).toBe(true);
  });
});

// --------------------------------------------------
// User validation
// --------------------------------------------------

describe("isUser", () => {
  it("accepts a valid user", () => {
    expect(isUser(makeUser())).toBe(true);
  });

  it("accepts a nullable last login", () => {
    expect(
      isUser(makeUser({
        last_login_at: null,
      })),
    ).toBe(true);
  });

  it("accepts structurally valid inactive users", () => {
    expect(
      isUser(makeUser({
        is_active: false,
      })),
    ).toBe(true);
  });

  it("accepts timestamps with UTC offsets", () => {
    expect(
      isUser(makeUser({
        last_login_at:
          "2026-01-01T14:30:00+05:30",
      })),
    ).toBe(true);
  });

  it("accepts fractional seconds", () => {
    expect(
      isUser(makeUser({
        last_login_at:
          "2026-01-01T09:00:00.123456Z",
      })),
    ).toBe(true);
  });

  it.each([
    null,
    [],
    undefined,
    "user",
  ])("rejects invalid user object %j", (value) => {
    expect(isUser(value)).toBe(false);
  });

  it.each([
    { id: "invalid" },
    { username: 123 },
    { username: "ab" },
    { username: "A".repeat(51) },
    { username: "OWNER" },
    { username: "_owner" },
    { username: "test owner" },
    { full_name: "" },
    { full_name: "   " },
    { full_name: "A".repeat(151) },
    { full_name: null },
    { is_active: "true" },
    { is_active: 1 },
    { role: null },
    { role: { code: "ADMIN" } },
    { last_login_at: "invalid-date" },
    { last_login_at: 123 },
    { last_login_at: undefined },
    { last_login_at: "2026-01-01" },
    { last_login_at: "2026-01-01T09:00:00" },
    { last_login_at: "2026-13-01T09:00:00Z" },
  ])("rejects invalid user fields %j", (fields) => {
    expect(
      isUser({
        ...makeUser(),
        ...fields,
      }),
    ).toBe(false);
  });

  it("accepts minimum username length", () => {
    expect(
      isUser(makeUser({
        username: "abc",
      })),
    ).toBe(true);
  });

  it("accepts maximum username length", () => {
    expect(
      isUser(makeUser({
        username: "a".repeat(50),
      })),
    ).toBe(true);
  });

  it("accepts maximum full name length", () => {
    expect(
      isUser(makeUser({
        full_name: "A".repeat(150),
      })),
    ).toBe(true);
  });
});

// --------------------------------------------------
// Login response validation
// --------------------------------------------------

describe("isLoginResponse", () => {
  it("accepts a valid login response", () => {
    expect(
      isLoginResponse(makeLoginResponse()),
    ).toBe(true);
  });

  it.each([
    null,
    [],
    {},
    { user: null },
  ])("rejects malformed login response %j", (value) => {
    expect(isLoginResponse(value)).toBe(false);
  });

  it("rejects an inactive user", () => {
    expect(
      isLoginResponse(makeLoginResponse({
        user: makeUser({
          is_active: false,
        }),
      })),
    ).toBe(false);
  });

  it("rejects an invalid CSRF token", () => {
    expect(
      isLoginResponse(makeLoginResponse({
        csrf_token: "invalid",
      })),
    ).toBe(false);
  });

  it("rejects an invalid expiration", () => {
    expect(
      isLoginResponse(makeLoginResponse({
        expires_at: "invalid",
      })),
    ).toBe(false);
  });
});

// --------------------------------------------------
// CSRF validation
// --------------------------------------------------

describe("isCsrfResponse", () => {
  it("accepts a valid CSRF token", () => {
    expect(
      isCsrfResponse(makeCsrfResponse()),
    ).toBe(true);
  });

  it("accepts URL-safe token characters", () => {
    expect(
      isCsrfResponse({
        csrf_token: "A_-".repeat(14) + "A",
      }),
    ).toBe(true);
  });

  it.each([
    "",
    "A".repeat(42),
    "A".repeat(44),
    "A".repeat(42) + "=",
    "A".repeat(42) + "/",
    "A".repeat(42) + "+",
    "A".repeat(42) + " ",
    null,
    undefined,
    123,
  ])("rejects malformed CSRF token %j", (token) => {
    expect(
      isCsrfResponse({
        csrf_token: token,
      }),
    ).toBe(false);
  });

  it.each([
    null,
    [],
    "token",
  ])("rejects invalid CSRF object %j", (value) => {
    expect(isCsrfResponse(value)).toBe(false);
  });
});

// --------------------------------------------------
// Session validation
// --------------------------------------------------

describe("isUserSession", () => {
  it("accepts a valid session", () => {
    expect(
      isUserSession(makeSession()),
    ).toBe(true);
  });

  it("accepts nullable IP and user agent", () => {
    expect(
      isUserSession(makeSession({
        ip_address: null,
        user_agent: null,
      })),
    ).toBe(true);
  });

  it("accepts a non-current session", () => {
    expect(
      isUserSession(makeSession({
        is_current: false,
      })),
    ).toBe(true);
  });

  it.each([
    null,
    [],
    undefined,
  ])("rejects invalid session object %j", (value) => {
    expect(isUserSession(value)).toBe(false);
  });

  it.each([
    { id: "invalid" },
    { ip_address: 123 },
    { user_agent: {} },
    { created_at: "invalid" },
    { last_activity_at: null },
    { expires_at: "invalid" },
    { is_current: "true" },
  ])("rejects invalid session fields %j", (fields) => {
    expect(
      isUserSession({
        ...makeSession(),
        ...fields,
      }),
    ).toBe(false);
  });

  it("rejects expiration before creation", () => {
    expect(
      isUserSession(makeSession({
        expires_at:
          "2026-01-01T08:00:00Z",
      })),
    ).toBe(false);
  });

  it("rejects expiration equal to creation", () => {
    expect(
      isUserSession(makeSession({
        expires_at:
          "2026-01-01T09:00:00Z",
      })),
    ).toBe(false);
  });

  it("rejects activity before creation", () => {
    expect(
      isUserSession(makeSession({
        last_activity_at:
          "2026-01-01T08:59:00Z",
      })),
    ).toBe(false);
  });

  it("rejects activity after expiration", () => {
    expect(
      isUserSession(makeSession({
        last_activity_at:
          "2026-01-01T22:00:00Z",
      })),
    ).toBe(false);
  });

  it("accepts activity equal to creation", () => {
    expect(
      isUserSession(makeSession({
        last_activity_at:
          "2026-01-01T09:00:00Z",
      })),
    ).toBe(true);
  });

  it("accepts activity equal to expiration", () => {
    expect(
      isUserSession(makeSession({
        last_activity_at:
          "2026-01-01T21:00:00Z",
      })),
    ).toBe(true);
  });
});

// --------------------------------------------------
// Session list validation
// --------------------------------------------------

describe("isSessionListResponse", () => {
  it("accepts a valid session list", () => {
    expect(
      isSessionListResponse(makeSessionList()),
    ).toBe(true);
  });

  it("accepts an empty session list", () => {
    expect(
      isSessionListResponse({
        sessions: [],
      }),
    ).toBe(true);
  });

  it.each([
    null,
    [],
    {},
    { sessions: null },
    { sessions: {} },
    { sessions: [null] },
    { sessions: [{}] },
  ])("rejects malformed session list %j", (value) => {
    expect(
      isSessionListResponse(value),
    ).toBe(false);
  });

  it("rejects duplicate session IDs", () => {
    expect(
      isSessionListResponse({
        sessions: [
          makeSession(),
          makeSession({
            is_current: false,
          }),
        ],
      }),
    ).toBe(false);
  });

  it("rejects multiple current sessions", () => {
    expect(
      isSessionListResponse({
        sessions: [
          makeSession(),
          makeSession({
            id: TEST_SECOND_SESSION_ID,
            is_current: true,
          }),
        ],
      }),
    ).toBe(false);
  });

  it("accepts no current session", () => {
    expect(
      isSessionListResponse({
        sessions: [
          makeSession({
            is_current: false,
          }),
        ],
      }),
    ).toBe(true);
  });
});

// --------------------------------------------------
// Message validation
// --------------------------------------------------

describe("isMessageResponse", () => {
  it("accepts a valid message", () => {
    expect(
      isMessageResponse(makeMessageResponse()),
    ).toBe(true);
  });

  it.each([
    null,
    [],
    {},
    { message: "" },
    { message: "   " },
    { message: null },
    { message: 123 },
  ])("rejects invalid message %j", (value) => {
    expect(
      isMessageResponse(value),
    ).toBe(false);
  });
});

// --------------------------------------------------
// Response parsers
// --------------------------------------------------

describe("Authentication response parsers", () => {
  it("parses a valid user", () => {
    const user = makeUser();

    expect(parseUser(user)).toEqual(user);
  });

  it("rejects an invalid user", () => {
    expect(() => parseUser(null))
      .toThrow(AuthResponseError);
  });

  it("rejects an inactive authenticated user", () => {
    expect(() =>
      parseUser(makeUser({
        is_active: false,
      })),
    ).toThrow(AuthResponseError);
  });

  it("parses a valid login response", () => {
    const response = makeLoginResponse();

    expect(
      parseLoginResponse(response),
    ).toEqual(response);
  });

  it("rejects an invalid login response", () => {
    expect(() =>
      parseLoginResponse({}),
    ).toThrow(AuthResponseError);
  });

  it("parses a valid CSRF response", () => {
    const response = makeCsrfResponse();

    expect(
      parseCsrfResponse(response),
    ).toEqual(response);
  });

  it("rejects an invalid CSRF response", () => {
    expect(() =>
      parseCsrfResponse({}),
    ).toThrow(AuthResponseError);
  });

  it("parses a valid session list", () => {
    const response = makeSessionList();

    expect(
      parseSessionListResponse(response),
    ).toEqual(response);
  });

  it("rejects an invalid session list", () => {
    expect(() =>
      parseSessionListResponse({}),
    ).toThrow(AuthResponseError);
  });

  it("parses a valid message", () => {
    const response = makeMessageResponse();

    expect(
      parseMessageResponse(response),
    ).toEqual(response);
  });

  it("rejects an invalid message", () => {
    expect(() =>
      parseMessageResponse({}),
    ).toThrow(AuthResponseError);
  });

  it("does not expose sensitive response data", () => {
    const response = {
      ...makeLoginResponse(),
      user: null,
    };

    expect(() =>
      parseLoginResponse(response),
    ).toThrow("Invalid authentication response.");

    try {
      parseLoginResponse(response);
    } catch (error) {
      expect(error).toBeInstanceOf(
        AuthResponseError,
      );

      expect((error as Error).message)
        .not.toContain(TEST_CSRF_TOKEN);
    }
  });

  it("provides the expected error name", () => {
    const error = new AuthResponseError();

    expect(error.name).toBe(
      "AuthResponseError",
    );

    expect(error.message).toBe(
      "Invalid authentication response.",
    );
  });
});
