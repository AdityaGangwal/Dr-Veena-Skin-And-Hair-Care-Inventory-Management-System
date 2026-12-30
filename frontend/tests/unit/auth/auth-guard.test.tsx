
import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import {
  describe,
  expect,
  it,
  vi,
} from "vitest";

import { AuthGuard } from "@/components/auth/auth-guard";

import {
  AuthContext,
  type AuthContextValue,
} from "@/contexts/auth-context";

import {
  makeAuthContext,
} from "../../fixtures/auth-context";

import {
  makeUser,
} from "../../fixtures/auth";

// --------------------------------------------------
// Next.js navigation mock
// --------------------------------------------------

const { replaceMock, routerMock } = vi.hoisted(() => {
  const replaceMock = vi.fn();

  return {
    replaceMock,
    routerMock: {
      replace: replaceMock,
    },
  };
});

vi.mock("next/navigation", () => ({
  useRouter: () => routerMock,
}));

// --------------------------------------------------
// Test fixtures
// --------------------------------------------------

function makeAuthenticatedContext(
  overrides: Partial<AuthContextValue> = {},
) {
  return makeAuthContext({
    state: {
      status: "authenticated",
      user: makeUser(),
    },
    isAuthenticated: true,
    ...overrides,
  });
}

function makeLoadingContext(
  overrides: Partial<AuthContextValue> = {},
) {
  return makeAuthContext({
    state: {
      status: "loading",
      user: null,
    },
    operation: "restoring",
    isLoading: true,
    isBusy: true,
    ...overrides,
  });
}

function makeErrorContext(
  overrides: Partial<AuthContextValue> = {},
) {
  return makeAuthContext({
    state: {
      status: "error",
      user: null,
      error: "Unable to verify session.",
    },
    ...overrides,
  });
}

// --------------------------------------------------
// Test helpers
// --------------------------------------------------

function renderGuard(
  context: AuthContextValue = makeAuthContext(),
) {
  const renderProtectedContent = vi.fn();

  function ProtectedContent() {
    renderProtectedContent();

    return (
      <section>
        <h1>Protected workspace</h1>
        <p>Confidential business content</p>
      </section>
    );
  }

  function createTree(
    value: AuthContextValue,
  ) {
    return (
      <AuthContext.Provider value={value}>
        <AuthGuard>
          <ProtectedContent />
        </AuthGuard>
      </AuthContext.Provider>
    );
  }

  const view = render(createTree(context));

  return {
    ...view,
    renderProtectedContent,

    updateContext(
      nextContext: AuthContextValue,
    ) {
      view.rerender(
        createTree(nextContext),
      );
    },
  };
}

function getProtectedContent() {
  return screen.getByRole("heading", {
    name: "Protected workspace",
  });
}

function queryProtectedContent() {
  return screen.queryByRole("heading", {
    name: "Protected workspace",
  });
}

function getRecoveryButton() {
  return screen.getByRole("button", {
    name: "Check session",
  });
}

function createDeferred() {
  let resolve!: () => void;
  let reject!: (reason?: unknown) => void;

  const promise = new Promise<void>(
    (done, fail) => {
      resolve = done;
      reject = fail;
    },
  );

  return {
    promise,
    resolve,
    reject,
  };
}

// --------------------------------------------------
// AuthGuard tests
// --------------------------------------------------

describe("AuthGuard", () => {
  // ------------------------------------------------
  // Initial session restoration
  // ------------------------------------------------

  describe("loading state", () => {
    it("displays session checking feedback", () => {
      renderGuard(
        makeLoadingContext(),
      );

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Checking your session...",
      );
    });

    it("withholds protected content while loading", () => {
      const view = renderGuard(
        makeLoadingContext(),
      );

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();
    });

    it("does not redirect during session restoration", () => {
      renderGuard(
        makeLoadingContext(),
      );

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Authenticated access
  // ------------------------------------------------

  describe("authenticated access", () => {
    it("renders protected content", () => {
      const view = renderGuard(
        makeAuthenticatedContext(),
      );

      expect(
        getProtectedContent(),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Confidential business content",
        ),
      ).toBeInTheDocument();

      expect(
        view.renderProtectedContent,
      ).toHaveBeenCalled();
    });

    it("does not redirect authenticated users", () => {
      renderGuard(
        makeAuthenticatedContext(),
      );

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("does not display loading feedback when authenticated and idle", () => {
      renderGuard(
        makeAuthenticatedContext(),
      );

      expect(
        screen.queryByRole("status"),
      ).not.toBeInTheDocument();
    });

    it("withholds protected content during a busy operation", () => {
      const view = renderGuard(
        makeAuthenticatedContext({
          isBusy: true,
          operation: "logging-in",
        }),
      );

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Checking your session...",
      );

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Unauthenticated access
  // ------------------------------------------------

  describe("unauthenticated access", () => {
    it("redirects unauthenticated users to login", async () => {
      renderGuard();

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/login",
        );
      });
    });

    it("never mounts protected content for unauthenticated users", () => {
      const view = renderGuard();

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();
    });

    it("displays redirect feedback", () => {
      renderGuard();

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Redirecting to sign in...",
      );
    });

    it("waits for busy operations before redirecting", async () => {
      const context = makeAuthContext({
        isBusy: true,
        operation: "logging-in",
      });

      const view = renderGuard(context);

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Checking your session...",
      );

      view.updateContext({
        ...context,
        isBusy: false,
        operation: "idle",
      });

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/login",
        );
      });
    });
  });

  // ------------------------------------------------
  // Session errors
  // ------------------------------------------------

  describe("session errors", () => {
    it("displays the session recovery interface", () => {
      renderGuard(
        makeErrorContext(),
      );

      expect(
        screen.getByRole("heading", {
          name: "Session unavailable",
        }),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Unable to verify your session",
        ),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Unable to verify session.",
        ),
      ).toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();
    });

    it("does not mount protected content in an error state", () => {
      const view = renderGuard(
        makeErrorContext(),
      );

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();
    });

    it("does not treat session errors as unauthenticated access", () => {
      renderGuard(
        makeErrorContext(),
      );

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("withholds recovery controls during busy operations", () => {
      renderGuard(
        makeErrorContext({
          isBusy: true,
          operation: "restoring",
        }),
      );

      expect(
        screen.queryByRole("button", {
          name: "Check session",
        }),
      ).not.toBeInTheDocument();

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Checking your session...",
      );

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Session recovery
  // ------------------------------------------------

  describe("session recovery", () => {
    it("requests session restoration", async () => {
      const user = userEvent.setup();
      const context = makeErrorContext();

      renderGuard(context);

      await user.click(
        getRecoveryButton(),
      );

      expect(
        context.restoreSession,
      ).toHaveBeenCalledOnce();
    });

    it("displays loading feedback during recovery", async () => {
      const user = userEvent.setup();
      const deferred = createDeferred();

      renderGuard(
        makeErrorContext({
          restoreSession: vi.fn(
            () => deferred.promise,
          ),
        }),
      );

      await user.click(
        getRecoveryButton(),
      );

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Checking your session...",
      );

      expect(
        screen.queryByRole("button", {
          name: "Check session",
        }),
      ).not.toBeInTheDocument();

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      await act(async () => {
        deferred.resolve();
      });

      expect(
        getRecoveryButton(),
      ).toBeEnabled();
    });

    it("prevents duplicate recovery requests", async () => {
      const deferred = createDeferred();

      const restoreSession = vi.fn(
        () => deferred.promise,
      );

      renderGuard(
        makeErrorContext({
          restoreSession,
        }),
      );

      const button = getRecoveryButton();

      act(() => {
        fireEvent.click(button);
        fireEvent.click(button);
      });

      expect(
        restoreSession,
      ).toHaveBeenCalledOnce();

      await act(async () => {
        deferred.resolve();
      });
    });

    it("displays sanitized recovery failure feedback", async () => {
      const user = userEvent.setup();

      const error = new Error(
        "Synthetic internal recovery details",
      );

      renderGuard(
        makeErrorContext({
          restoreSession: vi
            .fn()
            .mockRejectedValue(error),
        }),
      );

      await user.click(
        getRecoveryButton(),
      );

      expect(
        await screen.findByText(
          "Unable to check your session. Please try again.",
        ),
      ).toBeInTheDocument();

      expect(
        screen.queryByText(error.message),
      ).not.toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();
    });

    it("allows another recovery attempt after failure", async () => {
      const user = userEvent.setup();

      const restoreSession = vi
        .fn()
        .mockRejectedValueOnce(
          new Error("Synthetic failure"),
        )
        .mockResolvedValueOnce(undefined);

      renderGuard(
        makeErrorContext({
          restoreSession,
        }),
      );

      await user.click(
        getRecoveryButton(),
      );

      await screen.findByText(
        "Unable to check your session. Please try again.",
      );

      await user.click(
        getRecoveryButton(),
      );

      expect(
        restoreSession,
      ).toHaveBeenCalledTimes(2);

      expect(
        screen.queryByText(
          "Unable to check your session. Please try again.",
        ),
      ).not.toBeInTheDocument();

      expect(
        screen.getByText(
          "Unable to verify session.",
        ),
      ).toBeInTheDocument();
    });

    it("withholds authenticated content until local recovery finishes", async () => {
      const user = userEvent.setup();
      const deferred = createDeferred();

      const context = makeErrorContext({
        restoreSession: vi.fn(
          () => deferred.promise,
        ),
      });

      const view = renderGuard(context);

      await user.click(
        getRecoveryButton(),
      );

      view.updateContext(
        makeAuthenticatedContext(),
      );

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();

      await act(async () => {
        deferred.resolve();
      });

      expect(
        getProtectedContent(),
      ).toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Authentication state transitions
  // ------------------------------------------------

  describe("authentication state transitions", () => {
    it("renders protected content after successful session restoration", () => {
      const view = renderGuard(
        makeLoadingContext(),
      );

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();

      view.updateContext(
        makeAuthenticatedContext(),
      );

      expect(
        getProtectedContent(),
      ).toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("redirects when session restoration confirms no session", async () => {
      const view = renderGuard(
        makeLoadingContext(),
      );

      view.updateContext(
        makeAuthContext(),
      );

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/login",
        );
      });

      expect(
        view.renderProtectedContent,
      ).not.toHaveBeenCalled();
    });

    it("removes protected content when authentication is lost", async () => {
      const view = renderGuard(
        makeAuthenticatedContext(),
      );

      expect(
        getProtectedContent(),
      ).toBeInTheDocument();

      view.updateContext(
        makeAuthContext(),
      );

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/login",
        );
      });
    });

    it("displays recovery when an authenticated session becomes uncertain", () => {
      const view = renderGuard(
        makeAuthenticatedContext(),
      );

      view.updateContext(
        makeErrorContext(),
      );

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("renders protected content after authenticated recovery", async () => {
      const user = userEvent.setup();
      const context = makeErrorContext();

      const view = renderGuard(context);

      await user.click(
        getRecoveryButton(),
      );

      view.updateContext(
        makeAuthenticatedContext(),
      );

      expect(
        getProtectedContent(),
      ).toBeInTheDocument();

      expect(
        screen.queryByRole("button", {
          name: "Check session",
        }),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("redirects after unauthenticated recovery", async () => {
      const user = userEvent.setup();

      const view = renderGuard(
        makeErrorContext(),
      );

      await user.click(
        getRecoveryButton(),
      );

      view.updateContext(
        makeAuthContext(),
      );

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/login",
        );
      });

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();
    });

    it("restores protected rendering when a busy operation finishes", () => {
      const context =
        makeAuthenticatedContext({
          isBusy: true,
          operation: "logging-in",
        });

      const view = renderGuard(context);

      expect(
        queryProtectedContent(),
      ).not.toBeInTheDocument();

      view.updateContext({
        ...context,
        isBusy: false,
        operation: "idle",
      });

      expect(
        getProtectedContent(),
      ).toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });
});
