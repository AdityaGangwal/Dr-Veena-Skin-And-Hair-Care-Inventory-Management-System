
import { vi } from "vitest";

import type {
  AuthContextValue,
} from "@/contexts/auth-context";

export function makeAuthContext(
  overrides: Partial<AuthContextValue> = {},
) {
  const context = {
    state: {
      status: "unauthenticated",
      user: null,
    },

    operation: "idle",

    isAuthenticated: false,
    isLoading: false,
    isBusy: false,

    login: vi
      .fn<AuthContextValue["login"]>()
      .mockResolvedValue(undefined),

    logout: vi
      .fn<AuthContextValue["logout"]>()
      .mockResolvedValue(undefined),

    logoutAll: vi
      .fn<AuthContextValue["logoutAll"]>()
      .mockResolvedValue(undefined),

    restoreSession: vi
      .fn<AuthContextValue["restoreSession"]>()
      .mockResolvedValue(undefined),

    invalidateSession: vi.fn<
      AuthContextValue["invalidateSession"]
    >(),

    ...overrides,
  } satisfies AuthContextValue;

  return context;
}
