import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AuthProvider } from "@/contexts/auth-provider";
import { useAuth } from "@/hooks/use-auth";
import * as authApi from "@/lib/api/auth";
import { ApiError } from "@/lib/api/client";
import { makeUser, makeCsrfResponse } from "../../fixtures/auth";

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

describe("AuthProvider session restoration", () => {
  it("starts in loading state", () => {
    me.mockImplementation(() => new Promise(() => {}));
    const { result } = mountAuth();
    expect(result.current.state).toEqual({ status: "loading", user: null });
    expect(result.current.operation).toBe("restoring");
    expect(result.current.isLoading).toBe(true);
    expect(result.current.isBusy).toBe(true);
    expect(result.current.isAuthenticated).toBe(false);
  });

  it("restores a valid session in the expected request order", async () => {
    const user = makeUser();
    const order: string[] = [];
    me.mockImplementation(async () => { order.push("me"); return user; });
    csrf.mockImplementation(async () => { order.push("csrf"); return makeCsrfResponse(); });
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    expect(order).toEqual(["me", "csrf", "me"]);
    expect(result.current.state).toEqual({ status: "authenticated", user });
    expect(result.current.operation).toBe("idle");
    expect(result.current.isBusy).toBe(false);
    expect(result.current.isLoading).toBe(false);
  });

  it("passes the same abort signal to all restoration requests", async () => {
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    const signal = me.mock.calls[0][0];
    expect(signal).toBeInstanceOf(AbortSignal);
    expect(csrf).toHaveBeenCalledWith(signal);
    expect(me.mock.calls[1][0]).toBe(signal);
  });

  it("handles a missing or expired session", async () => {
    me.mockRejectedValueOnce(unauthorized());
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("unauthenticated"));
    expect(result.current.state.user).toBeNull();
    expect(result.current.operation).toBe("idle");
    expect(csrf).not.toHaveBeenCalled();
  });

  it("distinguishes network failure from missing authentication", async () => {
    me.mockRejectedValueOnce(new Error("Network unavailable"));
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("error"));
    expect(result.current.state.user).toBeNull();
    expect(result.current.isAuthenticated).toBe(false);
    expect(result.current.operation).toBe("idle");
    expect(csrf).not.toHaveBeenCalled();
  });

  it("fails closed when CSRF retrieval fails", async () => {
    csrf.mockRejectedValueOnce(new Error("CSRF unavailable"));
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("error"));
    expect(result.current.state.user).toBeNull();
    expect(me).toHaveBeenCalledTimes(1);
  });

  it("handles unauthorized CSRF retrieval", async () => {
    csrf.mockRejectedValueOnce(unauthorized());
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("unauthenticated"));
    expect(me).toHaveBeenCalledTimes(1);
  });

  it("handles session loss during identity reconfirmation", async () => {
    me.mockResolvedValueOnce(makeUser()).mockRejectedValueOnce(unauthorized());
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("unauthenticated"));
    expect(result.current.state.user).toBeNull();
  });

  const user = makeUser();
  it.each([
    ["user ID", makeUser({ id: "55555555-5555-4555-8555-555555555555" })],
    ["role ID", makeUser({ role: { ...user.role, id: "66666666-6666-4666-8666-666666666666" } })],
    ["role code", makeUser({ role: { ...user.role, code: "VIEWER" } })],
  ] as const)("rejects a changed %s during restoration", async (_field, changedUser) => {
    me.mockResolvedValueOnce(makeUser()).mockResolvedValueOnce(changedUser);
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("error"));
    expect(result.current.state.user).toBeNull();
    expect(result.current.isAuthenticated).toBe(false);
  });

  it("publishes the reconfirmed user details", async () => {
    const updated = makeUser({ full_name: "Updated Synthetic Owner" });
    me.mockResolvedValueOnce(makeUser()).mockResolvedValueOnce(updated);
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    expect(result.current.state.user).toEqual(updated);
  });

  it("supports manual session restoration", async () => {
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    await act(async () => { await result.current.restoreSession(); });
    expect(me).toHaveBeenCalledTimes(4);
    expect(csrf).toHaveBeenCalledTimes(2);
    expect(result.current.isAuthenticated).toBe(true);
  });

  it("recovers after a network failure", async () => {
    me.mockRejectedValueOnce(new Error("Network unavailable"));
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.state.status).toBe("error"));
    await act(async () => { await result.current.restoreSession(); });
    expect(result.current.isAuthenticated).toBe(true);
    expect(result.current.operation).toBe("idle");
  });

  it("does not expose tokens in the actual provider context", async () => {
    const { result } = mountAuth();
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    expect(result.current).not.toHaveProperty("csrfToken");
    expect(result.current).not.toHaveProperty("csrf_token");
    expect(result.current).not.toHaveProperty("sessionToken");
    expect(JSON.stringify(result.current)).not.toContain(makeCsrfResponse().csrf_token);
  });
});
