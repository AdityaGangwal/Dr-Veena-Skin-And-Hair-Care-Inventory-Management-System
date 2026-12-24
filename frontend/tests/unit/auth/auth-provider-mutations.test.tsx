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

describe("AuthProvider mutations", () => {
  it("logs in and publishes the returned user", async () => {
    const { result } = await ready();
    await act(async () => { await result.current.login(credentials); });
    expect(login).toHaveBeenCalledExactlyOnceWith(credentials);
    expect(result.current.state).toEqual({ status: "authenticated", user: makeUser() });
    expect(result.current.operation).toBe("idle");
    expect(result.current).not.toHaveProperty("csrfToken");
  });

  it("rejects invalid credentials without authenticating", async () => {
    const { result } = await ready();
    const error = unauthorized();
    login.mockRejectedValueOnce(error);
    await act(async () => { await expect(result.current.login(credentials)).rejects.toBe(error); });
    expect(result.current.state.status).toBe("unauthenticated");
    expect(result.current.isBusy).toBe(false);
  });

  it("preserves rate limit errors and retry information", async () => {
    const { result } = await ready();
    const error = new ApiError("Too many requests.", 429, 60);
    login.mockRejectedValueOnce(error);
    await act(async () => { await expect(result.current.login(credentials)).rejects.toBe(error); });
    expect(result.current.state.status).toBe("error");
    expect(error.retryAfter).toBe(60);
    expect(result.current.isBusy).toBe(false);
  });

  it("requires restoration after an uncertain login outcome", async () => {
    const { result } = await ready();
    const error = new Error("Network unavailable");
    login.mockRejectedValueOnce(error);
    await act(async () => { await expect(result.current.login(credentials)).rejects.toBe(error); });
    expect(result.current.state.status).toBe("error");
    await act(async () => { await expect(result.current.login(credentials)).rejects.toThrow("Verify your session"); });
    expect(login).toHaveBeenCalledTimes(1);
    await act(async () => { await result.current.restoreSession(); });
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("rejects login while already authenticated", async () => {
    const { result } = await ready(true);
    await act(async () => { await expect(result.current.login(credentials)).rejects.toThrow(); });
    expect(login).not.toHaveBeenCalled();
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("uses the new login CSRF token for logout", async () => {
    const { result } = await ready();
    const token = "B".repeat(43);
    login.mockResolvedValueOnce(makeLoginResponse({ csrf_token: token }));
    await act(async () => { await result.current.login(credentials); });
    await act(async () => { await result.current.logout(); });
    expect(logout).toHaveBeenCalledExactlyOnceWith(token);
    expect(result.current.state.status).toBe("unauthenticated");
  });

  it.each([false, true])("logs out successfully (all sessions: %s)", async (all) => {
    const { result } = await ready(true);
    await act(async () => { await (all ? result.current.logoutAll() : result.current.logout()); });
    expect(all ? logoutAll : logout).toHaveBeenCalledExactlyOnceWith(makeCsrfResponse().csrf_token);
    expect(all ? logout : logoutAll).not.toHaveBeenCalled();
    expect(result.current.state).toEqual({ status: "unauthenticated", user: null });
    expect(result.current.operation).toBe("idle");
  });

  it("treats current-session logout 401 as locally unauthenticated", async () => {
    const { result } = await ready(true);
    logout.mockRejectedValueOnce(unauthorized());
    await act(async () => { await result.current.logout(); });
    expect(result.current.state.status).toBe("unauthenticated");
  });

  it("does not report logout-all success on 401", async () => {
    const { result } = await ready(true);
    const error = unauthorized();
    logoutAll.mockRejectedValueOnce(error);
    await act(async () => { await expect(result.current.logoutAll()).rejects.toBe(error); });
    expect(result.current.state.status).toBe("unauthenticated");
  });

  it.each([false, true])("fails closed on uncertain logout (all sessions: %s)", async (all) => {
    const { result } = await ready(true);
    const error = new Error("Network unavailable");
    (all ? logoutAll : logout).mockRejectedValueOnce(error);
    await act(async () => { await expect(all ? result.current.logoutAll() : result.current.logout()).rejects.toBe(error); });
    expect(result.current.state.status).toBe("error");
    expect(result.current.state.user).toBeNull();
    expect(result.current.isBusy).toBe(false);
    await act(async () => { await expect(result.current.login(credentials)).rejects.toThrow("Verify your session"); });
    expect(login).not.toHaveBeenCalled();
  });

  it.each([false, true])("rejects logout without a session (all sessions: %s)", async (all) => {
    const { result } = await ready();
    await act(async () => { await expect(all ? result.current.logoutAll() : result.current.logout()).rejects.toThrow(); });
    expect(logout).not.toHaveBeenCalled();
    expect(logoutAll).not.toHaveBeenCalled();
  });

  it("blocks a second login while the first is pending", async () => {
    const { result } = await ready();
    const response = makeLoginResponse();
    let resolve!: (value: typeof response) => void;
    login.mockImplementationOnce(() => new Promise(r => { resolve = r; }));
    let pending!: Promise<void>;
    act(() => { pending = result.current.login(credentials); });
    expect(result.current.operation).toBe("logging-in");
    await act(async () => { await expect(result.current.login(credentials)).rejects.toThrow("already in progress"); });
    expect(login).toHaveBeenCalledTimes(1);
    await act(async () => { resolve(response); await pending; });
    expect(result.current.isAuthenticated).toBe(true);
  });
});
