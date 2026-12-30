
import {
  act,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import {
  describe,
  expect,
  it,
  vi,
} from "vitest";

import DashboardView from "@/components/dashboard/dashboard-view";

import {
  AuthContext,
  type AuthContextValue,
} from "@/contexts/auth-context";

import {
  makeAuthContext,
} from "../../fixtures/auth-context";

import {
  makeUser,
  makeRole,
} from "../../fixtures/auth";

// --------------------------------------------------
// Authentication fixtures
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

// --------------------------------------------------
// Test helpers
// --------------------------------------------------

function renderDashboard(
  context: AuthContextValue =
    makeAuthenticatedContext(),
) {
  function createTree(
    value: AuthContextValue,
  ) {
    return (
      <AuthContext.Provider value={value}>
        <DashboardView />
      </AuthContext.Provider>
    );
  }

  const view = render(
    createTree(context),
  );

  return {
    ...view,

    updateContext(
      nextContext: AuthContextValue,
    ) {
      view.rerender(
        createTree(nextContext),
      );
    },
  };
}

function getSignOutButton() {
  return screen.getByRole("button", {
    name: "Sign out",
  });
}

function querySignOutButton() {
  return screen.queryByRole("button", {
    name: "Sign out",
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
// DashboardView tests
// --------------------------------------------------

describe("DashboardView", () => {
  // ------------------------------------------------
  // Workspace rendering
  // ------------------------------------------------

  describe("workspace rendering", () => {
    it("renders the business workspace", () => {
      renderDashboard();

      expect(
        screen.getByRole("main"),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Veena Business OS",
        ),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Internal business workspace",
        ),
      ).toBeInTheDocument();
    });

    it("displays the authenticated workspace indicator", () => {
      renderDashboard();

      expect(
        screen.getByText(
          "Authenticated workspace",
        ),
      ).toBeInTheDocument();
    });

    it("displays the authenticated user's full name", () => {
      const user = makeUser({
        full_name: "Synthetic Workspace Owner",
      });

      renderDashboard(
        makeAuthenticatedContext({
          state: {
            status: "authenticated",
            user,
          },
        }),
      );

      expect(
        screen.getByRole("heading", {
          level: 1,
          name: "Welcome, Synthetic Workspace Owner.",
        }),
      ).toBeInTheDocument();
    });

    it("displays the authenticated user's actual role", () => {
      const user = makeUser({
        role: makeRole({
          code: "MANAGER",
          name: "Manager",
        }),
      });

      renderDashboard(
        makeAuthenticatedContext({
          state: {
            status: "authenticated",
            user,
          },
        }),
      );

      expect(
        screen.getByText(
          "You are signed in as Manager.",
        ),
      ).toBeInTheDocument();
    });

    it("renders an enabled sign-out button", () => {
      renderDashboard();

      expect(
        getSignOutButton(),
      ).toBeEnabled();

      expect(
        getSignOutButton(),
      ).toHaveAttribute(
        "type",
        "button",
      );
    });
  });

  // ------------------------------------------------
  // Business module placeholders
  // ------------------------------------------------

  describe("business modules", () => {
    it.each([
      {
        name: "Inventory",
        description:
          "Manage products, stock and raw materials.",
      },
      {
        name: "Sales",
        description:
          "Manage orders and customer transactions.",
      },
      {
        name: "Finance",
        description:
          "Monitor expenses, revenue and payments.",
      },
    ])(
      "renders the $name module placeholder",
      ({ name, description }) => {
        renderDashboard();

        const heading =
          screen.getByRole("heading", {
            level: 2,
            name,
          });

        const section =
          heading.closest("section");

        expect(section).not.toBeNull();

        if (!section) {
          throw new Error(
            "Business module section was not found.",
          );
        }

        expect(
          within(section).getByText(
            description,
          ),
        ).toBeInTheDocument();

        expect(
          within(section).getByText(
            "Coming in a future phase",
          ),
        ).toBeInTheDocument();
      },
    );

    it("renders exactly three business module headings", () => {
      renderDashboard();

      expect(
        screen.getAllByRole("heading", {
          level: 2,
        }),
      ).toHaveLength(3);
    });

    it("displays the development workspace notification", () => {
      renderDashboard();

      expect(
        screen.getByText(
          "Development workspace",
        ),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          /Authentication is active\. Business modules and dashboard analytics will be implemented in upcoming development phases\./,
        ),
      ).toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Authentication-dependent rendering
  // ------------------------------------------------

  describe("authentication-dependent rendering", () => {
    it("does not render for unauthenticated users", () => {
      const view = renderDashboard(
        makeAuthContext(),
      );

      expect(
        view.container,
      ).toBeEmptyDOMElement();

      expect(
        querySignOutButton(),
      ).not.toBeInTheDocument();
    });

    it("does not render while authentication is loading", () => {
      const view = renderDashboard(
        makeAuthContext({
          state: {
            status: "loading",
            user: null,
          },

          operation: "restoring",
          isLoading: true,
          isBusy: true,
        }),
      );

      expect(
        view.container,
      ).toBeEmptyDOMElement();
    });

    it("does not render when session verification fails", () => {
      const view = renderDashboard(
        makeAuthContext({
          state: {
            status: "error",
            user: null,
            error:
              "Unable to verify session.",
          },
        }),
      );

      expect(
        view.container,
      ).toBeEmptyDOMElement();
    });

    it("removes workspace content when authentication is lost", () => {
      const view = renderDashboard();

      expect(
        screen.getByRole("main"),
      ).toBeInTheDocument();

      view.updateContext(
        makeAuthContext(),
      );

      expect(
        screen.queryByRole("main"),
      ).not.toBeInTheDocument();

      expect(
        querySignOutButton(),
      ).not.toBeInTheDocument();
    });

    it("updates the displayed identity when the authenticated user changes", () => {
      const view = renderDashboard(
        makeAuthenticatedContext({
          state: {
            status: "authenticated",
            user: makeUser({
              full_name: "First Test User",
            }),
          },
        }),
      );

      expect(
        screen.getByRole("heading", {
          name: "Welcome, First Test User.",
        }),
      ).toBeInTheDocument();

      view.updateContext(
        makeAuthenticatedContext({
          state: {
            status: "authenticated",
            user: makeUser({
              full_name: "Second Test User",
            }),
          },
        }),
      );

      expect(
        screen.queryByRole("heading", {
          name: "Welcome, First Test User.",
        }),
      ).not.toBeInTheDocument();

      expect(
        screen.getByRole("heading", {
          name: "Welcome, Second Test User.",
        }),
      ).toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Logout operation
  // ------------------------------------------------

  describe("logout operation", () => {
    it("invokes logout when sign out is clicked", async () => {
      const user = userEvent.setup();

      const context =
        makeAuthenticatedContext();

      renderDashboard(context);

      await user.click(
        getSignOutButton(),
      );

      expect(
        context.logout,
      ).toHaveBeenCalledExactlyOnceWith();
    });

    it("does not invoke logoutAll for ordinary sign out", async () => {
      const user = userEvent.setup();

      const context =
        makeAuthenticatedContext();

      renderDashboard(context);

      await user.click(
        getSignOutButton(),
      );

      expect(
        context.logout,
      ).toHaveBeenCalledOnce();

      expect(
        context.logoutAll,
      ).not.toHaveBeenCalled();
    });

    it("disables sign out during busy operations", async () => {
      const user = userEvent.setup();

      const context =
        makeAuthenticatedContext({
          isBusy: true,
          operation: "logging-out",
        });

      renderDashboard(context);

      expect(
        getSignOutButton(),
      ).toBeDisabled();

      await user.click(
        getSignOutButton(),
      );

      expect(
        context.logout,
      ).not.toHaveBeenCalled();
    });

    it("enables sign out when the busy operation finishes", () => {
      const context =
        makeAuthenticatedContext({
          isBusy: true,
          operation: "logging-in",
        });

      const view =
        renderDashboard(context);

      expect(
        getSignOutButton(),
      ).toBeDisabled();

      view.updateContext({
        ...context,
        isBusy: false,
        operation: "idle",
      });

      expect(
        getSignOutButton(),
      ).toBeEnabled();
    });

    it("prevents duplicate logout requests while logout is pending", async () => {
      const deferred =
        createDeferred();

      const logout = vi.fn(
        () => deferred.promise,
      );

      renderDashboard(
        makeAuthenticatedContext({
          logout,
        }),
      );

      const button =
        getSignOutButton();

      act(() => {
        fireEvent.click(button);
        fireEvent.click(button);
        fireEvent.click(button);
      });

      expect(
        logout,
      ).toHaveBeenCalledOnce();

      await act(async () => {
        deferred.resolve();
      });
    });

    it("releases the logout lock after completion", async () => {
      const user = userEvent.setup();

      const context =
        makeAuthenticatedContext();

      renderDashboard(context);

      await user.click(
        getSignOutButton(),
      );

      await user.click(
        getSignOutButton(),
      );

      expect(
        context.logout,
      ).toHaveBeenCalledTimes(2);
    });

    it("does not independently remove the workspace before authentication state changes", async () => {
      const user = userEvent.setup();

      const context =
        makeAuthenticatedContext();

      const view =
        renderDashboard(context);

      await user.click(
        getSignOutButton(),
      );

      expect(
        context.logout,
      ).toHaveBeenCalledOnce();

      expect(
        screen.getByRole("main"),
      ).toBeInTheDocument();

      view.updateContext(
        makeAuthContext(),
      );

      expect(
        screen.queryByRole("main"),
      ).not.toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Logout failure handling
  // ------------------------------------------------

  describe("logout failure handling", () => {
    it("displays sanitized logout failure feedback", async () => {
      const user = userEvent.setup();

      const error = new Error(
        "Synthetic internal server details",
      );

      renderDashboard(
        makeAuthenticatedContext({
          logout: vi
            .fn()
            .mockRejectedValue(error),
        }),
      );

      await user.click(
        getSignOutButton(),
      );

      expect(
        await screen.findByText(
          "Sign out unsuccessful",
        ),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Unable to complete sign out. Please check your session.",
        ),
      ).toBeInTheDocument();

      expect(
        screen.queryByText(
          error.message,
        ),
      ).not.toBeInTheDocument();
    });

    it("releases the logout lock after failure", async () => {
      const user = userEvent.setup();

      const logout = vi
        .fn()
        .mockRejectedValueOnce(
          new Error("Synthetic failure"),
        )
        .mockResolvedValueOnce(undefined);

      renderDashboard(
        makeAuthenticatedContext({
          logout,
        }),
      );

      await user.click(
        getSignOutButton(),
      );

      await screen.findByText(
        "Sign out unsuccessful",
      );

      await user.click(
        getSignOutButton(),
      );

      expect(
        logout,
      ).toHaveBeenCalledTimes(2);
    });

    it("clears previous logout feedback when retrying", async () => {
      const user = userEvent.setup();

      const deferred =
        createDeferred();

      const logout = vi
        .fn()
        .mockRejectedValueOnce(
          new Error("Synthetic failure"),
        )
        .mockImplementationOnce(
          () => deferred.promise,
        );

      renderDashboard(
        makeAuthenticatedContext({
          logout,
        }),
      );

      await user.click(
        getSignOutButton(),
      );

      await screen.findByText(
        "Sign out unsuccessful",
      );

      await user.click(
        getSignOutButton(),
      );

      expect(
        screen.queryByText(
          "Sign out unsuccessful",
        ),
      ).not.toBeInTheDocument();

      expect(
        logout,
      ).toHaveBeenCalledTimes(2);

      await act(async () => {
        deferred.resolve();
      });
    });

    it("handles asynchronous logout rejection", async () => {
      const user = userEvent.setup();

      const deferred =
        createDeferred();

      renderDashboard(
        makeAuthenticatedContext({
          logout: vi.fn(
            () => deferred.promise,
          ),
        }),
      );

      await user.click(
        getSignOutButton(),
      );

      expect(
        screen.queryByText(
          "Sign out unsuccessful",
        ),
      ).not.toBeInTheDocument();

      await act(async () => {
        deferred.reject(
          new Error(
            "Synthetic delayed failure",
          ),
        );
      });

      expect(
        screen.getByText(
          "Sign out unsuccessful",
        ),
      ).toBeInTheDocument();
    });
  });
});
