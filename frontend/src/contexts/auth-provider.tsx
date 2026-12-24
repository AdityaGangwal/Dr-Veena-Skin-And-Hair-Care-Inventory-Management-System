"use client";
import { useState, useRef, useEffect, useCallback, useMemo, } from "react";
import type { ReactNode } from "react";
import { AuthContext, } from "@/contexts/auth-context";
import type { AuthContextValue, AuthOperationState, } from "@/contexts/auth-context";
import type { AuthState, LoginRequest, } from "@/types/auth";
import { login as loginApi, logout as logoutApi, logoutAll as logoutAllApi, getCurrentUser, getCsrfToken, isUnauthorizedError, isRateLimitError, getAuthErrorMessage, } from "@/lib/api/auth";
// --------------------------------------------------
// Provider properties
// --------------------------------------------------
interface AuthProviderProps {
    children: ReactNode;
}
// --------------------------------------------------
// Initial authentication state
// --------------------------------------------------
const INITIAL_AUTH_STATE: AuthState = {
    status: "loading",
    user: null,
};
// --------------------------------------------------
// Authentication provider
// --------------------------------------------------
export function AuthProvider({ children, }: AuthProviderProps) {
    // ------------------------------------------------
    // React state
    // ------------------------------------------------
    const [state, setState] = useState<AuthState>(INITIAL_AUTH_STATE);
    const [operation, setOperation] = useState<AuthOperationState>("restoring");
    // ------------------------------------------------
    // Private authentication references
    // ------------------------------------------------
    const csrfTokenRef = useRef<string | null>(null);
    const requestControllerRef = useRef<AbortController | null>(null);
    const requestIdRef = useRef(0);
    const mutationInProgressRef = useRef(false);
    const mountedRef = useRef(false);
    const stateRef = useRef<AuthState>(INITIAL_AUTH_STATE);
    const requiresRestoreRef = useRef(false);
    const channelRef = useRef<BroadcastChannel | null>(null);
    const pendingRemoteRestoreRef = useRef(false);

    const notifySessionChanged = useCallback(() => {
        try {
            channelRef.current?.postMessage({ type: "SESSION_CHANGED" });
        } catch {
            // Visibility-based verification remains available.
        }
    }, []);

    // Update the authoritative local snapshot before React re-renders.
    const publishState = useCallback((next: AuthState) => {
        stateRef.current = next;
        if (mountedRef.current) setState(next);
    }, []);
    // ------------------------------------------------
    // Cancel the current authentication request
    // ------------------------------------------------
    const cancelCurrentRequest = useCallback(() => {
        requestIdRef.current += 1;
        requestControllerRef.current?.abort();
        requestControllerRef.current = null;
    }, []);
    // ------------------------------------------------
    // Clear local authentication information
    // ------------------------------------------------
    const clearAuthentication = useCallback(() => {
        csrfTokenRef.current = null;
    }, []);
    // ------------------------------------------------
    // Invalidate local authentication state
    // ------------------------------------------------
    const invalidateSession = useCallback(() => {
        if (!mountedRef.current) return;
        cancelCurrentRequest();
        clearAuthentication();
        if (mutationInProgressRef.current) {
            requiresRestoreRef.current = true;
            publishState({
                status: "error",
                user: null,
                error: "Session changed during an authentication operation. Verify your session after it finishes.",
            });
            return;
        }
        publishState({
            status: "unauthenticated",
            user: null,
        });
        setOperation("idle");
    }, [
        cancelCurrentRequest,
        clearAuthentication,
        publishState,
    ]);
    // ------------------------------------------------
    // Restore an existing backend session
    // ------------------------------------------------
    const restoreSessionInternal = useCallback(async (initialRestore = false): Promise<void> => {
        if (!mountedRef.current) return;
        if (mutationInProgressRef.current) {
            throw new Error("An authentication operation is already in progress.");
        }
        cancelCurrentRequest();
        clearAuthentication();
        const controller = new AbortController();
        requestControllerRef.current = controller;
        const requestId = requestIdRef.current;
        const isCurrentRequest = () => mountedRef.current && requestIdRef.current === requestId &&
            !controller.signal.aborted;
        if (!initialRestore) {
            publishState({
                status: "loading",
                user: null,
            });
            setOperation("restoring");
        }
        try {
            // Step 1: Validate the existing session.
            const user = await getCurrentUser(controller.signal);
            if (!isCurrentRequest()) {
                return;
            }
            // Step 2: Retrieve the CSRF token.
            const csrfResponse = await getCsrfToken(controller.signal);
            if (!isCurrentRequest()) {
                return;
            }
            // Step 3: Reconfirm the authenticated identity.
            const confirmedUser = await getCurrentUser(controller.signal);
            if (!isCurrentRequest()) {
                return;
            }
            if (user.id !== confirmedUser.id ||
                user.role.id !== confirmedUser.role.id ||
                user.role.code !== confirmedUser.role.code) {
                throw new Error("Authentication identity changed during restoration.");
            }
            // Step 4: Store the CSRF token in memory.
            requiresRestoreRef.current = false;
            csrfTokenRef.current =
                csrfResponse.csrf_token;
            // Step 5: Publish the authenticated user.
            publishState({
                status: "authenticated",
                user: confirmedUser,
            });
        }
        catch (error) {
            // Ignore cancelled or superseded requests.
            if (!isCurrentRequest()) {
                return;
            }
            clearAuthentication();
            if (isUnauthorizedError(error)) {
                requiresRestoreRef.current = false;
                publishState({
                    status: "unauthenticated",
                    user: null,
                });
                return;
            }
            requiresRestoreRef.current = true;
            publishState({
                status: "error",
                user: null,
                error: getAuthErrorMessage(error, "restore-session"),
            });
        }
        finally {
            // Older requests must not modify newer state.
            if (isCurrentRequest()) {
                requestControllerRef.current = null;
                setOperation("idle");
            }
        }
    }, [
        cancelCurrentRequest,
        clearAuthentication,
        publishState,
    ]);
    const restoreSession = useCallback(async (): Promise<void> => {
        await restoreSessionInternal();
    }, [restoreSessionInternal]);
    // Revalidate on a remote change or when returning to this tab.
    const revalidateExternalSession = useCallback(() => {
        if (!mountedRef.current) return;
        if (mutationInProgressRef.current) {
            pendingRemoteRestoreRef.current = true;
            invalidateSession();
            return;
        }
        void restoreSessionInternal();
    }, [invalidateSession, restoreSessionInternal]);

    const finishMutation = useCallback(() => {
        mutationInProgressRef.current = false;
        notifySessionChanged();
        if (!mountedRef.current) return;
        setOperation("idle");
        if (pendingRemoteRestoreRef.current) {
            pendingRemoteRestoreRef.current = false;
            void restoreSessionInternal();
        }
    }, [notifySessionChanged, restoreSessionInternal]);

    // Restore session and subscribe to browser events on mount.
    useEffect(() => {
        mountedRef.current = true;
        let disposed = false;
        let channel: BroadcastChannel | null = null;
        const onMessage = (event: MessageEvent<unknown>) => {
            const data = event.data;
            if (typeof data === "object" && data !== null &&
                "type" in data && data.type === "SESSION_CHANGED") {
                revalidateExternalSession();
            }
        };
        try {
            if (typeof BroadcastChannel !== "undefined") {
                channel = new BroadcastChannel("veena-business-os-auth-v1");
                channel.addEventListener("message", onMessage);
                channelRef.current = channel;
            }
        } catch {
            channel?.close();
            channel = null;
            channelRef.current = null;
        }
        const onVisibilityChange = () => {
            if (document.visibilityState === "visible" &&
                !mutationInProgressRef.current) {
                revalidateExternalSession();
            }
        };
        document.addEventListener("visibilitychange", onVisibilityChange);
        queueMicrotask(() => {
            if (!disposed && !mutationInProgressRef.current) {
                void restoreSessionInternal(true);
            }
        });
        return () => {
            disposed = true;
            mountedRef.current = false;
            document.removeEventListener("visibilitychange", onVisibilityChange);
            channel?.removeEventListener("message", onMessage);
            channel?.close();
            channelRef.current = null;
            pendingRemoteRestoreRef.current = false;
            cancelCurrentRequest();
            clearAuthentication();
        };
    }, [restoreSessionInternal, revalidateExternalSession,
        cancelCurrentRequest, clearAuthentication]);
    // --------------------------------------------------
    // Login operation
    // --------------------------------------------------
    const login = useCallback(async (credentials: LoginRequest): Promise<void> => {
        if (mutationInProgressRef.current) {
            throw new Error("An authentication operation is already in progress.");
        }
        if (!mountedRef.current) throw new Error("Authentication provider is unavailable.");
        if (requiresRestoreRef.current) throw new Error("Verify your session before signing in again.");
        if (stateRef.current.status === "authenticated") {
            throw new Error("Please sign out before signing in again.");
        }
        if (stateRef.current.status === "loading") {
            throw new Error("Session verification is still in progress.");
        }
        mutationInProgressRef.current = true;
        cancelCurrentRequest();
        clearAuthentication();
        const requestId = requestIdRef.current;
        const isCurrentRequest = () => mountedRef.current && requestIdRef.current === requestId;
        setOperation("logging-in");
        publishState({
            status: "unauthenticated",
            user: null,
        });
        try {
            const response = await loginApi(credentials);
            if (!isCurrentRequest()) {
                throw new Error("Authentication operation was interrupted.");
            }
            csrfTokenRef.current =
                response.csrf_token;
            publishState({
                status: "authenticated",
                user: response.user,
            });
        }
        catch (error) {
            if (isCurrentRequest()) {
                clearAuthentication();
                if (isUnauthorizedError(error)) {
                    publishState({
                        status: "unauthenticated",
                        user: null,
                    });
                }
                else {
                    requiresRestoreRef.current = !isRateLimitError(error);
                    publishState({
                        status: "error",
                        user: null,
                        error: getAuthErrorMessage(error, "login"),
                    });
                }
            }
            throw error;
        }
        finally {
            finishMutation();
        }
    }, [
        publishState,
        cancelCurrentRequest,
        clearAuthentication,
        finishMutation,
    ]);
    // --------------------------------------------------
    // Shared logout implementation
    // --------------------------------------------------
    const performLogout = useCallback(async (allSessions: boolean): Promise<void> => {
        if (mutationInProgressRef.current) {
            throw new Error("An authentication operation is already in progress.");
        }
        if (!mountedRef.current) throw new Error("Authentication provider is unavailable.");
        if (stateRef.current.status !== "authenticated") {
            throw new Error("No authenticated session is available.");
        }
        const csrfToken = csrfTokenRef.current;
        if (csrfToken === null) {
            invalidateSession();
            throw new Error("Session security information is unavailable.");
        }
        mutationInProgressRef.current = true;
        cancelCurrentRequest();
        const requestId = requestIdRef.current;
        const isCurrentRequest = () => mountedRef.current && requestIdRef.current === requestId;
        setOperation(allSessions
            ? "logging-out-all"
            : "logging-out");
        publishState({ status: "loading", user: null });
        try {
            if (allSessions) {
                await logoutAllApi(csrfToken);
            }
            else {
                await logoutApi(csrfToken);
            }
            if (!isCurrentRequest()) {
                throw new Error("Authentication operation was interrupted.");
            }
            clearAuthentication();
            publishState({
                status: "unauthenticated",
                user: null,
            });
        }
        catch (error) {
            if (!isCurrentRequest()) {
                throw error;
            }
            clearAuthentication();
            if (isUnauthorizedError(error)) {
                publishState({
                    status: "unauthenticated",
                    user: null,
                });
                if (allSessions) throw error;
                return;
            }
            requiresRestoreRef.current = true;
            publishState({
                status: "error",
                user: null,
                error: getAuthErrorMessage(error, allSessions
                    ? "logout-all"
                    : "logout"),
            });
            throw error;
        }
        finally {
            finishMutation();
        }
    }, [
        publishState,
        cancelCurrentRequest,
        clearAuthentication,
        invalidateSession,
        finishMutation,
    ]);
    // --------------------------------------------------
    // Public logout operations
    // --------------------------------------------------
    const logout = useCallback(async (): Promise<void> => {
        await performLogout(false);
    }, [performLogout]);
    const logoutAll = useCallback(async (): Promise<void> => {
        await performLogout(true);
    }, [performLogout]);
    // ------------------------------------------------
    // Derived authentication flags
    // ------------------------------------------------
    const isAuthenticated = state.status === "authenticated";
    const isLoading = state.status === "loading";
    const isBusy = operation !== "idle";
    // ------------------------------------------------
    // Memoized context value
    // ------------------------------------------------
    const contextValue = useMemo<AuthContextValue>(() => ({
        state,
        operation,
        isAuthenticated,
        isLoading,
        isBusy,
        login,
        logout,
        logoutAll,
        restoreSession,
        invalidateSession,
    }), [
        state,
        operation,
        isAuthenticated,
        isLoading,
        isBusy,
        login,
        logout,
        logoutAll,
        restoreSession,
        invalidateSession,
    ]);
    // ------------------------------------------------
    // Provide authentication to child components
    // ------------------------------------------------
    return (<AuthContext.Provider value={contextValue}>
      {children}
    </AuthContext.Provider>);
}
