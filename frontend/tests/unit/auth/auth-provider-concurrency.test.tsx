import { StrictMode } from "react";
import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/contexts/auth-provider";
import { useAuth } from "@/hooks/use-auth";
import * as authApi from "@/lib/api/auth";
import { ApiError } from "@/lib/api/client";
import { makeUser, makeCsrfResponse, makeLoginResponse, makeMessageResponse } from "../../fixtures/auth";

vi.mock("@/lib/api/auth", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/lib/api/auth")>();
  return {
    ...actual,
    getCurrentUser: vi.fn(),
    getCsrfToken: vi.fn(),
    login: vi.fn(),
    logout: vi.fn(),
    logoutAll: vi.fn(),
  };
});

const me = vi.mocked(authApi.getCurrentUser);
const csrf = vi.mocked(authApi.getCsrfToken);

function mountAuth() {
  return renderHook(() => useAuth(), { wrapper: AuthProvider });
}

function unauthorized() {
  return new ApiError("Authentication required.", 401);
}

beforeEach(() => {
  vi.resetAllMocks();
  vi.stubGlobal("BroadcastChannel", undefined);
  me.mockResolvedValue(makeUser());
  csrf.mockResolvedValue(makeCsrfResponse());
});

const login = vi.mocked(authApi.login);
const logout = vi.mocked(authApi.logout);
const logoutAll = vi.mocked(authApi.logoutAll);
const credentials = { username: "test_owner", password: "Synthetic Test Password!" };

async function ready(authenticated = false) {
  if (!authenticated) me.mockRejectedValueOnce(unauthorized());
  const mounted = mountAuth();
  await waitFor(() => expect(mounted.result.current.state.status).toBe(authenticated ? "authenticated" : "unauthenticated"));
  return mounted;
}

beforeEach(() => {
  login.mockResolvedValue(makeLoginResponse());
  logout.mockResolvedValue(makeMessageResponse());
  logoutAll.mockResolvedValue(makeMessageResponse());
});

function deferred<T>() {
  let resolve!: (value: T) => void;
  let reject!: (reason?: unknown) => void;
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej; });
  return { promise, resolve, reject };
}

describe("AuthProvider concurrency and lifecycle", () => {
  it("blocks simultaneous login and restoration", async () => {
    const { result } = await ready();
    const pending = deferred<ReturnType<typeof makeLoginResponse>>();
    login.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const first = result.current.login(credentials);
      await expect(result.current.login(credentials)).rejects.toThrow("already in progress");
      await expect(result.current.restoreSession()).rejects.toThrow("already in progress");
      pending.resolve(makeLoginResponse());
      await first;
    });
    expect(login).toHaveBeenCalledTimes(1);
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("ignores a superseded restoration response", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeUser>>();
    me.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const old = result.current.restoreSession();
      const signal = me.mock.lastCall?.[0];
      me.mockRejectedValueOnce(unauthorized());
      await result.current.restoreSession();
      expect(signal?.aborted).toBe(true);
      pending.resolve(makeUser());
      await old;
    });
    expect(result.current.state.status).toBe("unauthenticated");
    expect(result.current.operation).toBe("idle");
  });

  it("cancels restoration when the session is invalidated", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeUser>>();
    me.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const restoring = result.current.restoreSession();
      const signal = me.mock.lastCall?.[0];
      result.current.invalidateSession();
      expect(signal?.aborted).toBe(true);
      pending.resolve(makeUser());
      await restoring;
    });
    expect(result.current.state.status).toBe("unauthenticated");
  });

  it("rejects a login result after local invalidation and requires verification", async () => {
    const { result } = await ready();
    const pending = deferred<ReturnType<typeof makeLoginResponse>>();
    login.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const first = result.current.login(credentials);
      const assertion = expect(first).rejects.toThrow("interrupted");
      result.current.invalidateSession();
      await expect(result.current.login(credentials)).rejects.toThrow("already in progress");
      pending.resolve(makeLoginResponse());
      await assertion;
    });
    expect(result.current.state.status).toBe("error");
    expect(result.current.isBusy).toBe(false);
    await expect(result.current.login(credentials)).rejects.toThrow("Verify your session");
    await act(async () => { await result.current.restoreSession(); });
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("aborts a pending read on unmount", async () => {
    const pending = deferred<ReturnType<typeof makeUser>>();
    me.mockReturnValueOnce(pending.promise);
    const { unmount } = mountAuth();
    await waitFor(() => expect(me).toHaveBeenCalledTimes(1));
    const signal = me.mock.lastCall?.[0];
    unmount();
    expect(signal?.aborted).toBe(true);
    await act(async () => { pending.resolve(makeUser()); await pending.promise; });
    expect(csrf).not.toHaveBeenCalled();
  });

  it("rejects a pending login result after unmount", async () => {
    const { result, unmount } = await ready();
    const pending = deferred<ReturnType<typeof makeLoginResponse>>();
    login.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const first = result.current.login(credentials);
      const assertion = expect(first).rejects.toThrow("interrupted");
      unmount();
      pending.resolve(makeLoginResponse());
      await assertion;
    });
  });

  it("releases the mutation lock after invalid credentials", async () => {
    const { result } = await ready();
    login.mockRejectedValueOnce(unauthorized());
    await act(async () => {
      await expect(result.current.login(credentials)).rejects.toBeInstanceOf(ApiError);
      await result.current.login(credentials);
    });
    expect(login).toHaveBeenCalledTimes(2);
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("uses current state even when calling an older login callback", async () => {
    const { result } = await ready();
    const oldLogin = result.current.login;
    await act(async () => { await oldLogin(credentials); });
    await expect(oldLogin(credentials)).rejects.toThrow("Please sign out");
    expect(login).toHaveBeenCalledTimes(1);
  });

  it("restores successfully under StrictMode", async () => {
    const { result } = renderHook(() => useAuth(), {
      wrapper: ({ children }) => <StrictMode><AuthProvider>{children}</AuthProvider></StrictMode>,
    });
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    expect(result.current.operation).toBe("idle");
    expect(me).toHaveBeenCalledTimes(2);
    expect(csrf).toHaveBeenCalledTimes(1);
  });
});
