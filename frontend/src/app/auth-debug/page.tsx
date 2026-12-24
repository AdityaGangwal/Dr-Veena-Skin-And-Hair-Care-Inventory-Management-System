
"use client";

import { useState } from "react";
import type { FormEvent } from "react";

import { useAuth } from "@/hooks/use-auth";

import {
  getAuthErrorMessage,
  isRateLimitError,
} from "@/lib/api/auth";

import type {
  AuthOperation,
} from "@/lib/api/auth";

export default function AuthDebugPage() {
  const {
    state,
    operation,
    isAuthenticated,
    isLoading,
    isBusy,
    login,
    logout,
    logoutAll,
    restoreSession,
  } = useAuth();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  async function handleLogin(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (isBusy) {
      return;
    }

    setMessage("");

    try {
      await login({
        username,
        password,
      });

      setMessage("Login request completed.");
    } catch (error) {
      if (
        isRateLimitError(error) &&
        error.retryAfter !== null
      ) {
        setMessage(
          `Too many attempts. Retry after ${error.retryAfter} seconds.`,
        );
      } else {
        setMessage(
          getAuthErrorMessage(error, "login"),
        );
      }
    } finally {
      setPassword("");
    }
  }

  async function handleOperation(
    action: () => Promise<void>,
    authOperation: AuthOperation,
  ) {
    if (isBusy) {
      return;
    }

    setMessage("");

    try {
      await action();

      setMessage(
        "Request completed. Check authentication state.",
      );
    } catch (error) {
      setMessage(
        getAuthErrorMessage(error, authOperation),
      );
    }
  }

  // This temporary diagnostic page must not
  // be available in production builds.

  if (process.env.NODE_ENV !== "development") {
    return <main>Page unavailable.</main>;
  }

  return (
    <main className="min-h-screen bg-[#F8F5ED] p-6 text-[#173D32]">
      <div className="mx-auto max-w-xl space-y-6">

        <header>
          <p className="text-sm text-[#66736B]">
            Veena Business OS
          </p>

          <h1 className="text-3xl font-bold">
            Authentication Diagnostics
          </h1>

          <p className="mt-2 text-sm">
            Temporary development testing page.
          </p>
        </header>

        <section className="space-y-3 rounded-xl border border-[#E2E7E2] bg-white p-5">
          <h2 className="text-lg font-semibold">
            Authentication State
          </h2>

          <p>Status: {state.status}</p>

          <p>Operation: {operation}</p>

          <p>
            Authenticated: {String(isAuthenticated)}
          </p>

          <p>Loading: {String(isLoading)}</p>

          <p>Busy: {String(isBusy)}</p>

          {state.status === "error" && (
            <p role="alert" className="text-red-700">
              {state.error}
            </p>
          )}

          {state.status === "authenticated" && (
            <div className="space-y-2 border-t border-[#E2E7E2] pt-3">
              <p>Name: {state.user.full_name}</p>
              <p>Username: {state.user.username}</p>
              <p>Role: {state.user.role.code}</p>
            </div>
          )}
        </section>

        {!isAuthenticated && !isLoading && (
          <form
            onSubmit={handleLogin}
            className="space-y-4 rounded-xl border border-[#E2E7E2] bg-white p-5"
          >
            <h2 className="text-lg font-semibold">
              Test Login
            </h2>

            <div>
              <label
                htmlFor="username"
                className="mb-1 block text-sm"
              >
                Username
              </label>

              <input
                id="username"
                value={username}
                onChange={(event) =>
                  setUsername(event.target.value)
                }
                autoComplete="username"
                required
                disabled={isBusy}
                className="w-full rounded-md border p-3"
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="mb-1 block text-sm"
              >
                Password
              </label>

              <input
                id="password"
                type="password"
                value={password}
                onChange={(event) =>
                  setPassword(event.target.value)
                }
                autoComplete="current-password"
                required
                disabled={isBusy}
                className="w-full rounded-md border p-3"
              />
            </div>

            <button
              type="submit"
              disabled={isBusy}
              className="w-full rounded-md bg-[#173D32] p-3 text-white disabled:opacity-50"
            >
              {operation === "logging-in"
                ? "Signing in..."
                : "Test Login"}
            </button>
          </form>
        )}

        <section className="space-y-3 rounded-xl border border-[#E2E7E2] bg-white p-5">
          <h2 className="text-lg font-semibold">
            Session Operations
          </h2>

          <button
            disabled={isBusy}
            onClick={() =>
              void handleOperation(
                restoreSession,
                "restore-session",
              )
            }
            className="w-full rounded-md border p-3 disabled:opacity-50"
          >
            Restore Session
          </button>

          <button
            disabled={isBusy || !isAuthenticated}
            onClick={() =>
              void handleOperation(logout, "logout")
            }
            className="w-full rounded-md bg-[#173D32] p-3 text-white disabled:opacity-50"
          >
            Logout
          </button>

          <button
            disabled={isBusy || !isAuthenticated}
            onClick={() => {
              if (
                window.confirm(
                  "Revoke all sessions for this account?",
                )
              ) {
                void handleOperation(
                  logoutAll,
                  "logout-all",
                );
              }
            }}
            className="w-full rounded-md bg-red-700 p-3 text-white disabled:opacity-50"
          >
            Logout All Devices
          </button>
        </section>

        {message && (
          <p
            role="status"
            className="rounded-md border bg-white p-4"
          >
            {message}
          </p>
        )}
      </div>
    </main>
  );
}
