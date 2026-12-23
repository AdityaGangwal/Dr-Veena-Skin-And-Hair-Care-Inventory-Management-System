/**
 * Runtime authentication response validation
 * for Veena Business OS.
 */

import type {
  RoleCode,
  Role,
  User,
  LoginResponse,
  CsrfResponse,
  UserSession,
  SessionListResponse,
  MessageResponse,
} from "@/types/auth";

// --------------------------------------------------
// Validation constants
// --------------------------------------------------

const ROLE_CODES: ReadonlySet<string> = new Set([
  "OWNER",
  "MANAGER",
  "INVENTORY_STAFF",
  "SALES_STAFF",
  "ACCOUNTANT",
  "VIEWER",
]);

const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

const TOKEN_PATTERN =
  /^[A-Za-z0-9_-]{43}$/;

const USERNAME_PATTERN =
  /^[a-z0-9][a-z0-9_.-]{2,49}$/;

const DATETIME_PATTERN =
  /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/;

// --------------------------------------------------
// Validation error
// --------------------------------------------------

export class AuthResponseError extends Error {
  constructor() {
    super("Invalid authentication response.");

    this.name = "AuthResponseError";
  }
}

// --------------------------------------------------
// Primitive validators
// --------------------------------------------------

function isRecord(
  value: unknown,
): value is Record<string, unknown> {
  return (
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value)
  );
}

function isNonEmptyString(
  value: unknown,
): value is string {
  return (
    typeof value === "string" &&
    value.trim().length > 0
  );
}

function isNullableString(
  value: unknown,
): value is string | null {
  return (
    value === null ||
    typeof value === "string"
  );
}

function isUuid(
  value: unknown,
): value is string {
  return (
    typeof value === "string" &&
    UUID_PATTERN.test(value)
  );
}

function isDateTime(
  value: unknown,
): value is string {
  return (
    typeof value === "string" &&
    DATETIME_PATTERN.test(value) &&
    Number.isFinite(Date.parse(value))
  );
}

function isNullableDateTime(
  value: unknown,
): value is string | null {
  return (
    value === null ||
    isDateTime(value)
  );
}

function isCsrfToken(
  value: unknown,
): value is string {
  return (
    typeof value === "string" &&
    TOKEN_PATTERN.test(value)
  );
}

// --------------------------------------------------
// Role validation
// --------------------------------------------------

export function isRoleCode(
  value: unknown,
): value is RoleCode {
  return (
    typeof value === "string" &&
    ROLE_CODES.has(value)
  );
}

export function isRole(
  value: unknown,
): value is Role {
  if (!isRecord(value)) {
    return false;
  }

  return (
    isUuid(value.id) &&
    isRoleCode(value.code) &&
    isNonEmptyString(value.name) &&
    value.name.length <= 100
  );
}

// --------------------------------------------------
// User validation
// --------------------------------------------------

export function isUser(
  value: unknown,
): value is User {
  if (!isRecord(value)) {
    return false;
  }

  return (
    isUuid(value.id) &&
    typeof value.username === "string" &&
    USERNAME_PATTERN.test(value.username) &&
    isNonEmptyString(value.full_name) &&
    value.full_name.length <= 150 &&
    typeof value.is_active === "boolean" &&
    isRole(value.role) &&
    isNullableDateTime(value.last_login_at)
  );
}

// --------------------------------------------------
// Login response validation
// --------------------------------------------------

export function isLoginResponse(
  value: unknown,
): value is LoginResponse {
  if (!isRecord(value)) {
    return false;
  }

  return (
    isUser(value.user) &&
    value.user.is_active === true &&
    isCsrfToken(value.csrf_token) &&
    isDateTime(value.expires_at)
  );
}

// --------------------------------------------------
// CSRF response validation
// --------------------------------------------------

export function isCsrfResponse(
  value: unknown,
): value is CsrfResponse {
  if (!isRecord(value)) {
    return false;
  }

  return isCsrfToken(value.csrf_token);
}

// --------------------------------------------------
// Session validation
// --------------------------------------------------

export function isUserSession(
  value: unknown,
): value is UserSession {
  if (!isRecord(value)) {
    return false;
  }

  if (
    !isUuid(value.id) ||
    !isNullableString(value.ip_address) ||
    !isNullableString(value.user_agent) ||
    !isDateTime(value.created_at) ||
    !isDateTime(value.last_activity_at) ||
    !isDateTime(value.expires_at) ||
    typeof value.is_current !== "boolean"
  ) {
    return false;
  }

  const createdAt = Date.parse(
    value.created_at,
  );

  const lastActivityAt = Date.parse(
    value.last_activity_at,
  );

  const expiresAt = Date.parse(
    value.expires_at,
  );

  return (
    expiresAt > createdAt &&
    lastActivityAt >= createdAt &&
    lastActivityAt <= expiresAt
  );
}

export function isSessionListResponse(
  value: unknown,
): value is SessionListResponse {
  if (!isRecord(value)) {
    return false;
  }

  if (
    !Array.isArray(value.sessions) ||
    !value.sessions.every(isUserSession)
  ) {
    return false;
  }

  const sessionIds = new Set(
    value.sessions.map(
      (session) => session.id,
    ),
  );

  const currentSessions =
    value.sessions.filter(
      (session) => session.is_current,
    );

  return (
    sessionIds.size === value.sessions.length &&
    currentSessions.length <= 1
  );
}

// --------------------------------------------------
// Generic message validation
// --------------------------------------------------

export function isMessageResponse(
  value: unknown,
): value is MessageResponse {
  if (!isRecord(value)) {
    return false;
  }

  return isNonEmptyString(value.message);
}

// --------------------------------------------------
// Typed response parsers
// --------------------------------------------------

export function parseUser(
  value: unknown,
): User {
  if (
    !isUser(value) ||
    !value.is_active
  ) {
    throw new AuthResponseError();
  }

  return value;
}

export function parseLoginResponse(
  value: unknown,
): LoginResponse {
  if (!isLoginResponse(value)) {
    throw new AuthResponseError();
  }

  return value;
}

export function parseCsrfResponse(
  value: unknown,
): CsrfResponse {
  if (!isCsrfResponse(value)) {
    throw new AuthResponseError();
  }

  return value;
}

export function parseSessionListResponse(
  value: unknown,
): SessionListResponse {
  if (!isSessionListResponse(value)) {
    throw new AuthResponseError();
  }

  return value;
}

export function parseMessageResponse(
  value: unknown,
): MessageResponse {
  if (!isMessageResponse(value)) {
    throw new AuthResponseError();
  }

  return value;
}