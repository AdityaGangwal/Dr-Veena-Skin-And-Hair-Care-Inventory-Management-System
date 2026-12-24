
import { useContext } from "react";
import type { ReactNode } from "react";

import {
  renderHook,
  act,
} from "@testing-library/react";

import {
  describe,
  it,
  expect,
  vi,
} from "vitest";

import {
  AuthContext,
} from "@/contexts/auth-context";

import type {
  AuthContextValue,
  AuthOperationState,
} from "@/contexts/auth-context";

import { useAuth } from "@/hooks/use-auth";

import { makeUser } from "../../fixtures/auth";

// --------------------------------------------------
// Test context factory
// --------------------------------------------------

function makeAuthContext(
  overrides: Partial<AuthContextValue> = {},
): AuthContextValue {
  return {
    state: {
      status: "unauthenticated",
      user: null,
    },

    operation: "idle",

    isAuthenticated: false,
    isLoading: false,
    isBusy: false,

    login: vi.fn(async () => {}),
    logout: vi.fn(async () => {}),
    logoutAll: vi.fn(async () => {}),
    restoreSession: vi.fn(async () => {}),
    invalidateSession: vi.fn(),

    ...overrides,
  };
}

// --------------------------------------------------
// Test provider wrapper
// --------------------------------------------------

function makeWrapper(value: AuthContextValue) {
  return function Wrapper({
    children,
  }: {
    children: ReactNode;
  }) {
    return (
      <AuthContext.Provider value={value}>
        {children}
      </AuthContext.Provider>
    );
  };
}

// --------------------------------------------------
// AuthContext tests
// --------------------------------------------------

describe("AuthContext", () => {
  it("defaults to null without a provider", () => {
    const { result } = renderHook(() =>
      useContext(AuthContext),
    );

    expect(result.current).toBeNull();
  });

  it("provides the supplied context value", () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useContext(AuthContext),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current).toBe(context);
  });
});

// --------------------------------------------------
// useAuth hook tests
// --------------------------------------------------

describe("useAuth", () => {
  it("throws when used outside a provider", () => {
    expect(() => {
      renderHook(() => useAuth());
    }).toThrow(
      "useAuth must be used within an AuthProvider.",
    );
  });

  it("returns the exact supplied context", () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current).toBe(context);
  });

  it("exposes unauthenticated state", () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current.state.status)
      .toBe("unauthenticated");

    expect(result.current.state.user)
      .toBeNull();

    expect(result.current.isAuthenticated)
      .toBe(false);

    expect(result.current.isLoading)
      .toBe(false);

    expect(result.current.isBusy)
      .toBe(false);
  });

  it("exposes authenticated user information", () => {
    const user = makeUser();

    const context = makeAuthContext({
      state: {
        status: "authenticated",
        user,
      },

      isAuthenticated: true,
    });

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current.state.status)
      .toBe("authenticated");

    expect(result.current.state.user)
      .toEqual(user);

    expect(result.current.isAuthenticated)
      .toBe(true);
  });

  it("exposes loading state", () => {
    const context = makeAuthContext({
      state: {
        status: "loading",
        user: null,
      },

      operation: "restoring",
      isLoading: true,
      isBusy: true,
    });

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current.state.status)
      .toBe("loading");

    expect(result.current.isLoading)
      .toBe(true);

    expect(result.current.isBusy)
      .toBe(true);

    expect(result.current.isAuthenticated)
      .toBe(false);
  });

  it("exposes authentication errors", () => {
    const context = makeAuthContext({
      state: {
        status: "error",
        user: null,
        error: "Session verification failed.",
      },
    });

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current.state).toEqual({
      status: "error",
      user: null,
      error: "Session verification failed.",
    });

    expect(result.current.isAuthenticated)
      .toBe(false);
  });

  // ------------------------------------------------
  // Operation state propagation
  // ------------------------------------------------

  const operations: AuthOperationState[] = [
    "idle",
    "restoring",
    "logging-in",
    "logging-out",
    "logging-out-all",
  ];

  it.each(operations)(
    "exposes the %s operation",
    (operation) => {
      const context = makeAuthContext({
        operation,
        isBusy: operation !== "idle",
      });

      const { result } = renderHook(
        () => useAuth(),
        {
          wrapper: makeWrapper(context),
        },
      );

      expect(result.current.operation)
        .toBe(operation);

      expect(result.current.isBusy)
        .toBe(operation !== "idle");
    },
  );

  // ------------------------------------------------
  // Authentication method contracts
  // ------------------------------------------------

  it("exposes the login method", async () => {
    const context = makeAuthContext();

    const credentials = {
      username: "test_owner",
      password: "Synthetic Test Password!",
    };

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    await result.current.login(credentials);

    expect(context.login)
      .toHaveBeenCalledExactlyOnceWith(
        credentials,
      );
  });

  it("exposes the logout method", async () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    await result.current.logout();

    expect(context.logout)
      .toHaveBeenCalledTimes(1);
  });

  it("exposes the logoutAll method", async () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    await result.current.logoutAll();

    expect(context.logoutAll)
      .toHaveBeenCalledTimes(1);
  });

  it("exposes the restoreSession method", async () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    await result.current.restoreSession();

    expect(context.restoreSession)
      .toHaveBeenCalledTimes(1);
  });

  it("exposes the invalidateSession method", () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    result.current.invalidateSession();

    expect(context.invalidateSession)
      .toHaveBeenCalledTimes(1);
  });

  it("preserves rejected authentication promises", async () => {
    const error = new Error("Login failed.");

    const context = makeAuthContext({
      login: vi.fn().mockRejectedValue(error),
    });

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    await expect(
      result.current.login({
        username: "test_owner",
        password: "Synthetic Test Password!",
      }),
    ).rejects.toBe(error);
  });

  // ------------------------------------------------
  // Context state propagation
  // ------------------------------------------------

  it("receives updated authentication context", () => {
    let currentContext = makeAuthContext();

    function Wrapper({
      children,
    }: {
      children: ReactNode;
    }) {
      return (
        <AuthContext.Provider value={currentContext}>
          {children}
        </AuthContext.Provider>
      );
    }

    const { result, rerender } = renderHook(
      () => useAuth(),
      {
        wrapper: Wrapper,
      },
    );

    expect(result.current.state.status)
      .toBe("unauthenticated");

    const user = makeUser();

    act(() => {
      currentContext = makeAuthContext({
        state: {
          status: "authenticated",
          user,
        },

        isAuthenticated: true,
      });

      rerender();
    });

    expect(result.current.state.status)
      .toBe("authenticated");

    expect(result.current.state.user)
      .toEqual(user);

    expect(result.current.isAuthenticated)
      .toBe(true);
  });

  it("does not expose a CSRF token in the context contract", () => {
    const context = makeAuthContext();

    const { result } = renderHook(
      () => useAuth(),
      {
        wrapper: makeWrapper(context),
      },
    );

    expect(result.current)
      .not.toHaveProperty("csrfToken");

    expect(result.current)
      .not.toHaveProperty("csrf_token");

    expect(result.current)
      .not.toHaveProperty("sessionToken");
  });
});
