/**
 * Authentication API functions
 * for Veena Business OS.
 */

import {
  apiRequest,
  ApiError,
} from "./client";

import {
  parseUser,
  parseLoginResponse,
  parseCsrfResponse,
  parseSessionListResponse,
  parseMessageResponse,
} from "./auth-validation";

import type {
  User,
  LoginRequest,
  LoginResponse,
  CsrfResponse,
  ChangePasswordRequest,
  SessionListResponse,
  MessageResponse,
} from "@/types/auth";

// --------------------------------------------------
// Configuration
// --------------------------------------------------

const AUTH_BASE = "/auth";

const STANDARD_TIMEOUT = 15000;
const PASSWORD_TIMEOUT = 30000;

const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

// --------------------------------------------------
// Login
// --------------------------------------------------

export async function login(
  credentials: LoginRequest,
  signal?: AbortSignal,
): Promise<LoginResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/login`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(credentials),
      timeoutMs: PASSWORD_TIMEOUT,
      signal,
    },
  );

  return parseLoginResponse(response);
}

// --------------------------------------------------
// Current user
// --------------------------------------------------

export async function getCurrentUser(
  signal?: AbortSignal,
): Promise<User> {
  const response = await apiRequest(
    `${AUTH_BASE}/me`,
    {
      method: "GET",
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseUser(response);
}

// --------------------------------------------------
// CSRF token
// --------------------------------------------------

export async function getCsrfToken(
  signal?: AbortSignal,
): Promise<CsrfResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/csrf`,
    {
      method: "GET",
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseCsrfResponse(response);
}

// --------------------------------------------------
// Logout current session
// --------------------------------------------------

export async function logout(
  csrfToken: string,
  signal?: AbortSignal,
): Promise<MessageResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/logout`,
    {
      method: "POST",
      csrfToken,
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseMessageResponse(response);
}

// --------------------------------------------------
// Logout all sessions
// --------------------------------------------------

export async function logoutAll(
  csrfToken: string,
  signal?: AbortSignal,
): Promise<MessageResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/logout-all`,
    {
      method: "POST",
      csrfToken,
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseMessageResponse(response);
}

// --------------------------------------------------
// List active sessions
// --------------------------------------------------

export async function getSessions(
  signal?: AbortSignal,
): Promise<SessionListResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/sessions`,
    {
      method: "GET",
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseSessionListResponse(response);
}

// --------------------------------------------------
// Revoke an individual session
// --------------------------------------------------

export async function revokeSession(
  sessionId: string,
  csrfToken: string,
  signal?: AbortSignal,
): Promise<MessageResponse> {
  if (!UUID_PATTERN.test(sessionId)) {
    throw new Error("Invalid session ID.");
  }

  const response = await apiRequest(
    `${AUTH_BASE}/sessions/${encodeURIComponent(sessionId)}`,
    {
      method: "DELETE",
      csrfToken,
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseMessageResponse(response);
}

// --------------------------------------------------
// Change password
// --------------------------------------------------

export async function changePassword(
  credentials: ChangePasswordRequest,
  csrfToken: string,
  signal?: AbortSignal,
): Promise<MessageResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/change-password`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(credentials),
      csrfToken,
      timeoutMs: PASSWORD_TIMEOUT,
      signal,
    },
  );

  return parseMessageResponse(response);
}

// --------------------------------------------------
// Record meaningful user activity
// --------------------------------------------------

export async function recordActivity(
  csrfToken: string,
  signal?: AbortSignal,
): Promise<MessageResponse> {
  const response = await apiRequest(
    `${AUTH_BASE}/activity`,
    {
      method: "POST",
      csrfToken,
      timeoutMs: STANDARD_TIMEOUT,
      signal,
    },
  );

  return parseMessageResponse(response);
}

// --------------------------------------------------
// Authentication error handling
// --------------------------------------------------

export type AuthOperation =
  | "login"
  | "restore-session"
  | "logout"
  | "logout-all"
  | "get-sessions"
  | "revoke-session"
  | "change-password"
  | "activity";

export function isUnauthorizedError(
  error: unknown,
): boolean {
  return (
    error instanceof ApiError &&
    error.status === 401
  );
}

export function isRateLimitError(
  error: unknown,
): error is ApiError {
  return (
    error instanceof ApiError &&
    error.status === 429
  );
}

export function getAuthErrorMessage(
  error: unknown,
  operation: AuthOperation,
): string {
  if (error instanceof ApiError) {
    switch (error.status) {
      case 400:
        return operation === "change-password"
          ? "Current password is incorrect."
          : "Invalid authentication request.";

      case 401:
        return operation === "login"
          ? "Invalid username or password."
          : "Your session is no longer valid. Please sign in again.";

      case 403:
        return "Security validation failed. Refresh the page and try again.";

      case 404:
        return operation === "revoke-session"
          ? "Session not found or already removed."
          : "Requested resource not found.";

      case 422:
        return "Please check the information you entered.";

      case 429:
        return "Too many attempts. Please try again later.";

      case 500:
      case 502:
      case 503:
      case 504:
        return "Authentication service temporarily unavailable.";

      default:
        return "Unable to complete the authentication request.";
    }
  }

  return "Unable to complete the request. Please check your connection and try again.";
}