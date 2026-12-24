"use client";

import { createContext } from "react";

import type {
  AuthState,
  LoginRequest,
} from "@/types/auth";

// --------------------------------------------------
// Authentication operation state
// --------------------------------------------------

export type AuthOperationState =
  | "idle"
  | "restoring"
  | "logging-in"
  | "logging-out"
  | "logging-out-all";

// --------------------------------------------------
// Authentication context contract
// --------------------------------------------------

export interface AuthContextValue {
  // Current authentication state
  state: AuthState;

  // Current authentication operation
  operation: AuthOperationState;

  // Derived authentication flags
  isAuthenticated: boolean;
  isLoading: boolean;
  isBusy: boolean;

  // Authentication operations
  login: (
    credentials: LoginRequest,
  ) => Promise<void>;

  logout: () => Promise<void>;

  logoutAll: () => Promise<void>;

  restoreSession: () => Promise<void>;

  // Local authentication invalidation
  invalidateSession: () => void;
}

// --------------------------------------------------
// React authentication context
// --------------------------------------------------

export const AuthContext =
  createContext<AuthContextValue | null>(
    null,
  );