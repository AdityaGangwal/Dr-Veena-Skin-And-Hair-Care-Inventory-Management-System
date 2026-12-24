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

describe("AuthProvider defensive edge cases", () => {
  it("ignores a cancelled CSRF response", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeCsrfResponse>>();
    csrf.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const restoring = result.current.restoreSession();
      await Promise.resolve();
      expect(csrf).toHaveBeenCalledTimes(2);
      const signal = csrf.mock.lastCall?.[0];
      result.current.invalidateSession();
      expect(signal?.aborted).toBe(true);
      pending.resolve(makeCsrfResponse());
      await restoring;
    });
    expect(me).toHaveBeenCalledTimes(3);
    expect(result.current.state.status).toBe("unauthenticated");
    expect(result.current.operation).toBe("idle");
  });

  it("ignores cancelled identity reconfirmation", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeUser>>();
    me.mockResolvedValueOnce(makeUser()).mockReturnValueOnce(pending.promise);
    await act(async () => {
      const restoring = result.current.restoreSession();
      await Promise.resolve();
      await Promise.resolve();
      expect(me).toHaveBeenCalledTimes(4);
      const signal = me.mock.lastCall?.[0];
      result.current.invalidateSession();
      expect(signal?.aborted).toBe(true);
      pending.resolve(makeUser());
      await restoring;
    });
    expect(result.current.state.status).toBe("unauthenticated");
    expect(result.current.operation).toBe("idle");
  });

  it("ignores a rejected obsolete restoration", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeUser>>();
    me.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const old = result.current.restoreSession();
      await result.current.restoreSession();
      pending.reject(new Error("Obsolete network failure"));
      await old;
    });
    expect(result.current.isAuthenticated).toBe(true);
    expect(result.current.operation).toBe("idle");
  });

  it("restores when the channel constructor throws", async () => {
    vi.stubGlobal("BroadcastChannel", class {
      constructor() { throw new Error("Channel unavailable"); }
    });
    const { result } = await ready(true);
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("closes a channel when listener registration fails", async () => {
    const close = vi.fn();
    vi.stubGlobal("BroadcastChannel", class {
      close = close;
      addEventListener() { throw new Error("Listener unavailable"); }
    });
    const { result } = await ready(true);
    expect(close).toHaveBeenCalledTimes(1);
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("blocks login during initial verification", async () => {
    const pending = deferred<ReturnType<typeof makeUser>>();
    me.mockReturnValueOnce(pending.promise);
    const { result } = mountAuth();
    await waitFor(() => expect(me).toHaveBeenCalledTimes(1));
    await expect(result.current.login(credentials)).rejects.toThrow("Session verification is still in progress");
    expect(login).not.toHaveBeenCalled();
    await act(async () => { pending.resolve(makeUser()); await pending.promise; });
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
  });

  it("blocks both logout operations during login", async () => {
    const { result } = await ready();
    const pending = deferred<ReturnType<typeof makeLoginResponse>>();
    login.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const first = result.current.login(credentials);
      await expect(result.current.logout()).rejects.toThrow("already in progress");
      await expect(result.current.logoutAll()).rejects.toThrow("already in progress");
      pending.resolve(makeLoginResponse());
      await first;
    });
    expect(logout).not.toHaveBeenCalled();
    expect(logoutAll).not.toHaveBeenCalled();
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("rejects a successful logout response after invalidation", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeMessageResponse>>();
    logout.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const first = result.current.logout();
      const assertion = expect(first).rejects.toThrow("interrupted");
      result.current.invalidateSession();
      pending.resolve(makeMessageResponse());
      await assertion;
    });
    expect(result.current.state.status).toBe("error");
    expect(result.current.operation).toBe("idle");
  });

  it("preserves an interrupted logout failure", async () => {
    const { result } = await ready(true);
    const pending = deferred<ReturnType<typeof makeMessageResponse>>();
    const failure = unauthorized();
    logoutAll.mockReturnValueOnce(pending.promise);
    await act(async () => {
      const first = result.current.logoutAll();
      const assertion = expect(first).rejects.toBe(failure);
      result.current.invalidateSession();
      pending.reject(failure);
      await assertion;
    });
    expect(result.current.state.status).toBe("error");
    expect(result.current.operation).toBe("idle");
  });

  it("rejects retained mutation callbacks after unmount", async () => {
    const { result, unmount } = await ready(true);
    const old = result.current;
    unmount();
    await expect(old.login(credentials)).rejects.toThrow("provider is unavailable");
    await expect(old.logout()).rejects.toThrow("provider is unavailable");
    const calls = me.mock.calls.length;
    await old.restoreSession();
    old.invalidateSession();
    expect(me).toHaveBeenCalledTimes(calls);
    expect(login).not.toHaveBeenCalled();
    expect(logout).not.toHaveBeenCalled();
  });
});
