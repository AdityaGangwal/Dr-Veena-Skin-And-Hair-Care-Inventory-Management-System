/**
 * Authentication types for Veena Business OS.
 *
 * These interfaces represent the FastAPI
 * authentication request and response schemas.
 */

// --------------------------------------------------
// Role definitions
// --------------------------------------------------

export type RoleCode =
  | "OWNER"
  | "MANAGER"
  | "INVENTORY_STAFF"
  | "SALES_STAFF"
  | "ACCOUNTANT"
  | "VIEWER";

export interface Role {
  id: string;
  code: RoleCode;
  name: string;
}

// --------------------------------------------------
// User
// --------------------------------------------------

export interface User {
  id: string;
  username: string;
  full_name: string;
  is_active: boolean;
  role: Role;
  last_login_at: string | null;
}

// --------------------------------------------------
// Login
// --------------------------------------------------

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  user: User;
  csrf_token: string;
  expires_at: string;
}

// --------------------------------------------------
// CSRF
// --------------------------------------------------

export interface CsrfResponse {
  csrf_token: string;
}

// --------------------------------------------------
// Password management
// --------------------------------------------------

export interface ChangePasswordRequest {
  current_password: string;
  new_password: string;
}

// --------------------------------------------------
// Session management
// --------------------------------------------------

export interface UserSession {
  id: string;
  ip_address: string | null;
  user_agent: string | null;
  created_at: string;
  last_activity_at: string;
  expires_at: string;
  is_current: boolean;
}

export interface SessionListResponse {
  sessions: UserSession[];
}

// --------------------------------------------------
// Generic authentication response
// --------------------------------------------------

export interface MessageResponse {
  message: string;
}

// --------------------------------------------------
// Authentication state
// --------------------------------------------------

export type AuthStatus =
  | "loading"
  | "authenticated"
  | "unauthenticated"
  | "error";

export type AuthState =
  | {
      status: "loading";
      user: null;
    }
  | {
      status: "authenticated";
      user: User;
    }
  | {
      status: "unauthenticated";
      user: null;
    }
  | {
      status: "error";
      user: null;
      error: string;
    };