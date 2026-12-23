import type {
  Role,
  User,
  LoginResponse,
  CsrfResponse,
  UserSession,
  SessionListResponse,
  MessageResponse,
} from "@/types/auth";

// Synthetic identifiers
export const TEST_ROLE_ID =
  "11111111-1111-4111-8111-111111111111";

export const TEST_USER_ID =
  "22222222-2222-4222-8222-222222222222";

export const TEST_SESSION_ID =
  "33333333-3333-4333-8333-333333333333";

export const TEST_SECOND_SESSION_ID =
  "44444444-4444-4444-8444-444444444444";

// Synthetic CSRF token
export const TEST_CSRF_TOKEN =
  "A".repeat(43);

// Fixed timestamps
export const TEST_CREATED_AT =
  "2026-01-01T09:00:00Z";

export const TEST_ACTIVITY_AT =
  "2026-01-01T09:15:00Z";

export const TEST_EXPIRES_AT =
  "2026-01-01T21:00:00Z";

// Role fixture
export function makeRole(
  overrides: Partial<Role> = {},
): Role {
  return {
    id: TEST_ROLE_ID,
    code: "OWNER",
    name: "Owner",
    ...overrides,
  };
}

// User fixture
export function makeUser(
  overrides: Partial<User> = {},
): User {
  return {
    id: TEST_USER_ID,
    username: "test_owner",
    full_name: "Synthetic Test Owner",
    is_active: true,
    role: makeRole(),
    last_login_at: TEST_CREATED_AT,
    ...overrides,
  };
}

// Login response fixture
export function makeLoginResponse(
  overrides: Partial<LoginResponse> = {},
): LoginResponse {
  return {
    user: makeUser(),
    csrf_token: TEST_CSRF_TOKEN,
    expires_at: TEST_EXPIRES_AT,
    ...overrides,
  };
}

// CSRF response fixture
export function makeCsrfResponse(
  overrides: Partial<CsrfResponse> = {},
): CsrfResponse {
  return {
    csrf_token: TEST_CSRF_TOKEN,
    ...overrides,
  };
}

// Session fixture
export function makeSession(
  overrides: Partial<UserSession> = {},
): UserSession {
  return {
    id: TEST_SESSION_ID,
    ip_address: "192.0.2.10",
    user_agent: "Synthetic Test Browser",
    created_at: TEST_CREATED_AT,
    last_activity_at: TEST_ACTIVITY_AT,
    expires_at: TEST_EXPIRES_AT,
    is_current: true,
    ...overrides,
  };
}

// Session list fixture
export function makeSessionList(
  overrides: Partial<SessionListResponse> = {},
): SessionListResponse {
  return {
    sessions: [
      makeSession(),
      makeSession({
        id: TEST_SECOND_SESSION_ID,
        is_current: false,
      }),
    ],
    ...overrides,
  };
}

// Message response fixture
export function makeMessageResponse(
  overrides: Partial<MessageResponse> = {},
): MessageResponse {
  return {
    message: "Operation completed successfully.",
    ...overrides,
  };
}