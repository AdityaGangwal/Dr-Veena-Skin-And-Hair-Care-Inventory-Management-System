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
  vi.stubGlobal("BroadcastChannel", MockChannel);
  channels.length = 0;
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

const channels: MockChannel[] = [];
class MockChannel extends EventTarget {
  postMessage = vi.fn();
  close = vi.fn();
  constructor(public readonly name: string) {
    super();
    channels.push(this);
  }
  receive(data: unknown) {
    this.dispatchEvent(new MessageEvent("message", { data }));
  }
}

function channel() {
  return channels[0];
}

describe("AuthProvider cross-tab synchronization", () => {
  it("opens the expected channel without broadcasting restoration", async () => {
    await ready(true);
    expect(channels).toHaveLength(1);
    expect(channel().name).toBe("veena-business-os-auth-v1");
    expect(channel().postMessage).not.toHaveBeenCalled();
  });

  it("broadcasts only a session change after login", async () => {
    const { result } = await ready();
    await act(async () => { await result.current.login(credentials); });
    expect(channel().postMessage).toHaveBeenCalledExactlyOnceWith({ type: "SESSION_CHANGED" });
  });

  it.each(["logout", "logoutAll"] as const)("broadcasts after %s", async (method) => {
    const { result } = await ready(true);
    await act(async () => { await result.current[method](); });
    expect(channel().postMessage).toHaveBeenCalledExactlyOnceWith({ type: "SESSION_CHANGED" });
  });

  it("revalidates remote changes without echoing the message", async () => {
    const { result } = await ready(true);
    me.mockRejectedValueOnce(unauthorized());
    await act(async () => { channel().receive({ type: "SESSION_CHANGED" }); });
    expect(result.current.state.status).toBe("unauthenticated");
    expect(me).toHaveBeenCalledTimes(3);
    expect(channel().postMessage).not.toHaveBeenCalled();
  });

  it("ignores unrelated messages", async () => {
    await ready(true);
    await act(async () => {
      for (const data of [null, "SESSION_CHANGED", {}, { type: "OTHER" }]) channel().receive(data);
    });
    expect(me).toHaveBeenCalledTimes(2);
  });

  it("defers remote revalidation until a pending login settles", async () => {
    const { result } = await ready();
    const pending = deferred<ReturnType<typeof makeLoginResponse>>();
    login.mockReturnValueOnce(pending.promise);
    let outcome!: Promise<unknown>;
    act(() => {
      outcome = result.current.login(credentials).catch((error: unknown) => error);
    });
    act(() => { channel().receive({ type: "SESSION_CHANGED" }); });
    expect(result.current.isAuthenticated).toBe(false);
    expect(me).toHaveBeenCalledTimes(1);
    await act(async () => {
      pending.resolve(makeLoginResponse());
      expect(await outcome).toBeInstanceOf(Error);
    });
    await waitFor(() => expect(result.current.isAuthenticated).toBe(true));
    expect(me).toHaveBeenCalledTimes(3);
    expect(channel().postMessage).toHaveBeenCalledTimes(1);
  });

  it("revalidates when visible but not when hidden", async () => {
    const { result } = await ready(true);
    const visibility = vi.spyOn(document, "visibilityState", "get").mockReturnValue("hidden");
    act(() => { document.dispatchEvent(new Event("visibilitychange")); });
    expect(me).toHaveBeenCalledTimes(2);
    visibility.mockReturnValue("visible");
    me.mockRejectedValueOnce(unauthorized());
    await act(async () => { document.dispatchEvent(new Event("visibilitychange")); });
    expect(result.current.state.status).toBe("unauthenticated");
    expect(me).toHaveBeenCalledTimes(3);
  });

  it("closes the channel and removes listeners on unmount", async () => {
    const { unmount } = await ready(true);
    const old = channel();
    vi.spyOn(document, "visibilityState", "get").mockReturnValue("visible");
    unmount();
    expect(old.close).toHaveBeenCalledTimes(1);
    old.receive({ type: "SESSION_CHANGED" });
    document.dispatchEvent(new Event("visibilitychange"));
    expect(me).toHaveBeenCalledTimes(2);
  });

  it("works without BroadcastChannel", async () => {
    vi.stubGlobal("BroadcastChannel", undefined);
    const { result } = await ready();
    await act(async () => { await result.current.login(credentials); });
    expect(result.current.isAuthenticated).toBe(true);
    expect(channels).toHaveLength(0);
  });
});
