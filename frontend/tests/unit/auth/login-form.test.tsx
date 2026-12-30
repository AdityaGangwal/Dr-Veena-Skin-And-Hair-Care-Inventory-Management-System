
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

import { LoginForm } from "@/components/auth/login-form";

import {
  AuthContext,
  type AuthContextValue,
} from "@/contexts/auth-context";

import { ApiError } from "@/lib/api/client";

import {
  getAuthErrorMessage,
} from "@/lib/api/auth";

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
// Test helpers
// --------------------------------------------------

function renderLogin(
  context: AuthContextValue = makeAuthContext(),
) {
  const view = render(
    <AuthContext.Provider value={context}>
      <LoginForm />
    </AuthContext.Provider>,
  );

  return {
    ...view,

    updateContext(nextContext: AuthContextValue) {
      view.rerender(
        <AuthContext.Provider value={nextContext}>
          <LoginForm />
        </AuthContext.Provider>,
      );
    },
  };
}

function getUsernameInput() {
  return screen.getByLabelText(
    /^Username\s*\*?$/,
  );
}

function getPasswordInput() {
  return screen.getByLabelText(
    /^Password\s*\*?$/,
  );
}

function getSubmitButton() {
  return screen.getByRole("button", {
    name: "Sign in to workspace",
  });
}

function getRecoveryButton() {
  return screen.getByRole("button", {
    name: "Check session",
  });
}

function getForm() {
  const form = getUsernameInput().closest("form");

  if (!form) {
    throw new Error("Login form was not found.");
  }

  return form;
}

async function fillCredentials(
  user: ReturnType<typeof userEvent.setup>,
  username = "test_owner",
  password = "Synthetic123",
) {
  await user.type(
    getUsernameInput(),
    username,
  );

  await user.type(
    getPasswordInput(),
    password,
  );
}

function createDeferred() {
  let resolve!: () => void;

  const promise = new Promise<void>((done) => {
    resolve = done;
  });

  return {
    promise,
    resolve,
  };
}

// --------------------------------------------------
// Rendering and accessibility
// --------------------------------------------------

describe("LoginForm", () => {
  describe("rendering and accessibility", () => {
    it("renders both credential fields", () => {
      renderLogin();

      expect(
        getUsernameInput(),
      ).toBeInTheDocument();

      expect(
        getPasswordInput(),
      ).toBeInTheDocument();
    });

    it("renders an enabled sign-in button", () => {
      renderLogin();

      expect(
        getSubmitButton(),
      ).toBeEnabled();
    });

    it("provides accessible required fields", () => {
      renderLogin();

      expect(
        getUsernameInput(),
      ).toBeRequired();

      expect(
        getPasswordInput(),
      ).toBeRequired();

      expect(
        getUsernameInput(),
      ).toHaveAccessibleName("Username");

      expect(
        getPasswordInput(),
      ).toHaveAccessibleName("Password");
    });

    it("supports browser credential autocomplete", () => {
      renderLogin();

      expect(
        getUsernameInput(),
      ).toHaveAttribute(
        "autocomplete",
        "username",
      );

      expect(
        getPasswordInput(),
      ).toHaveAttribute(
        "autocomplete",
        "current-password",
      );
    });

    it("disables native browser form validation", () => {
      renderLogin();

      expect(
        getForm(),
      ).toHaveAttribute("novalidate");
    });

    it("does not submit when toggling password visibility", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await user.click(
        screen.getByRole("button", {
          name: "Show password",
        }),
      );

      expect(
        getPasswordInput(),
      ).toHaveAttribute("type", "text");

      expect(
        context.login,
      ).not.toHaveBeenCalled();

      expect(
        screen.queryByText(
          "Please enter your username.",
        ),
      ).not.toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Validation
  // ------------------------------------------------

  describe("validation", () => {
    it("shows errors when submitted empty", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await user.click(getSubmitButton());

      expect(
        screen.getByText(
          "Please enter your username.",
        ),
      ).toBeInTheDocument();

      expect(
        screen.getByText(
          "Please enter your password.",
        ),
      ).toBeInTheDocument();

      expect(
        context.login,
      ).not.toHaveBeenCalled();
    });

    it("focuses username when both fields are invalid", async () => {
      const user = userEvent.setup();

      renderLogin();

      await user.click(getSubmitButton());

      expect(
        getUsernameInput(),
      ).toHaveFocus();
    });

    it("focuses password when only password is invalid", async () => {
      const user = userEvent.setup();

      renderLogin();

      await user.type(
        getUsernameInput(),
        "test_owner",
      );

      await user.click(getSubmitButton());

      expect(
        getPasswordInput(),
      ).toHaveFocus();
    });

    it("clears only the edited username error", async () => {
      const user = userEvent.setup();

      renderLogin();

      await user.click(getSubmitButton());

      await user.type(
        getUsernameInput(),
        "test_owner",
      );

      expect(
        screen.queryByText(
          "Please enter your username.",
        ),
      ).not.toBeInTheDocument();

      expect(
        screen.getByText(
          "Please enter your password.",
        ),
      ).toBeInTheDocument();
    });

    it("clears only the edited password error", async () => {
      const user = userEvent.setup();

      renderLogin();

      await user.click(getSubmitButton());

      await user.type(
        getPasswordInput(),
        "Synthetic123",
      );

      expect(
        screen.queryByText(
          "Please enter your password.",
        ),
      ).not.toBeInTheDocument();

      expect(
        screen.getByText(
          "Please enter your username.",
        ),
      ).toBeInTheDocument();
    });

    it("rejects an invalid username", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await fillCredentials(
        user,
        "invalid@username",
      );

      await user.click(getSubmitButton());

      expect(
        screen.getByText(
          "Please enter a valid username.",
        ),
      ).toBeInTheDocument();

      expect(
        context.login,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Authentication submission
  // ------------------------------------------------

  describe("authentication submission", () => {
    it("submits valid credentials to login", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        context.login,
      ).toHaveBeenCalledExactlyOnceWith({
        username: "test_owner",
        password: "Synthetic123",
      });
    });

    it("normalizes the submitted username", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await fillCredentials(
        user,
        "  TEST_OWNER  ",
      );

      await user.click(getSubmitButton());

      expect(
        context.login,
      ).toHaveBeenCalledExactlyOnceWith({
        username: "test_owner",
        password: "Synthetic123",
      });

      expect(
        getUsernameInput(),
      ).toHaveValue("test_owner");
    });

    it("preserves password whitespace", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await fillCredentials(
        user,
        "test_owner",
        "  Synthetic123  ",
      );

      await user.click(getSubmitButton());

      expect(
        context.login,
      ).toHaveBeenCalledExactlyOnceWith({
        username: "test_owner",
        password: "  Synthetic123  ",
      });
    });

    it("supports submission with Enter", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      renderLogin(context);

      await user.type(
        getUsernameInput(),
        "test_owner",
      );

      await user.type(
        getPasswordInput(),
        "Synthetic123{Enter}",
      );

      expect(
        context.login,
      ).toHaveBeenCalledExactlyOnceWith({
        username: "test_owner",
        password: "Synthetic123",
      });
    });

    it("clears password before authentication completes", async () => {
      const user = userEvent.setup();
      const deferred = createDeferred();

      const login = vi.fn(
        () => deferred.promise,
      );

      renderLogin(
        makeAuthContext({ login }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(login).toHaveBeenCalledOnce();

      expect(
        getPasswordInput(),
      ).toHaveValue("");

      await act(async () => {
        deferred.resolve();
      });
    });

    it("disables controls during submission", async () => {
      const user = userEvent.setup();
      const deferred = createDeferred();

      renderLogin(
        makeAuthContext({
          login: vi.fn(
            () => deferred.promise,
          ),
        }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        getUsernameInput(),
      ).toBeDisabled();

      expect(
        getPasswordInput(),
      ).toBeDisabled();

      expect(
        screen.getByRole("button", {
          name: "Signing in...",
        }),
      ).toBeDisabled();

      expect(
        getForm(),
      ).toHaveAttribute(
        "aria-busy",
        "true",
      );

      await act(async () => {
        deferred.resolve();
      });

      expect(
        getSubmitButton(),
      ).toBeEnabled();
    });

    it("prevents duplicate submissions", async () => {
      const user = userEvent.setup();
      const deferred = createDeferred();

      const login = vi.fn(
        () => deferred.promise,
      );

      renderLogin(
        makeAuthContext({ login }),
      );

      await fillCredentials(user);

      const form = getForm();

      act(() => {
        fireEvent.submit(form);
        fireEvent.submit(form);
      });

      expect(login).toHaveBeenCalledOnce();

      await act(async () => {
        deferred.resolve();
      });
    });

    it("does not navigate until authentication state is confirmed", async () => {
      const user = userEvent.setup();

      renderLogin();

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Authentication failures
  // ------------------------------------------------

  describe("authentication failures", () => {
    it("displays incorrect credentials feedback", async () => {
      const user = userEvent.setup();

      const login = vi.fn().mockRejectedValue(
        new ApiError(
          "Unauthorized",
          401,
        ),
      );

      renderLogin(
        makeAuthContext({ login }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        await screen.findByText(
          "Invalid username or password.",
        ),
      ).toBeInTheDocument();

      expect(
        getPasswordInput(),
      ).toHaveValue("");

      expect(
        getSubmitButton(),
      ).toBeEnabled();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("displays rate-limit feedback", async () => {
      const user = userEvent.setup();

      const error = new ApiError(
        "Too many requests",
        429,
        60,
      );

      renderLogin(
        makeAuthContext({
          login: vi.fn().mockRejectedValue(
            error,
          ),
        }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        await screen.findByText(
          getAuthErrorMessage(
            error,
            "login",
          ),
        ),
      ).toBeInTheDocument();

      expect(
        getPasswordInput(),
      ).toHaveValue("");
    });

    it("displays sanitized network failure feedback", async () => {
      const user = userEvent.setup();

      const error = new Error(
        "Synthetic internal network details",
      );

      renderLogin(
        makeAuthContext({
          login: vi.fn().mockRejectedValue(
            error,
          ),
        }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        await screen.findByText(
          getAuthErrorMessage(
            error,
            "login",
          ),
        ),
      ).toBeInTheDocument();

      expect(
        screen.queryByText(error.message),
      ).not.toBeInTheDocument();

      expect(
        getPasswordInput(),
      ).toHaveValue("");
    });

    it("clears submission feedback when username is edited", async () => {
      const user = userEvent.setup();

      renderLogin(
        makeAuthContext({
          login: vi.fn().mockRejectedValue(
            new ApiError(
              "Unauthorized",
              401,
            ),
          ),
        }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      await screen.findByText(
        "Invalid username or password.",
      );

      await user.type(
        getUsernameInput(),
        "2",
      );

      expect(
        screen.queryByText(
          "Invalid username or password.",
        ),
      ).not.toBeInTheDocument();
    });

    it("clears submission feedback when password is edited", async () => {
      const user = userEvent.setup();

      renderLogin(
        makeAuthContext({
          login: vi.fn().mockRejectedValue(
            new ApiError(
              "Unauthorized",
              401,
            ),
          ),
        }),
      );

      await fillCredentials(user);
      await user.click(getSubmitButton());

      await screen.findByText(
        "Invalid username or password.",
      );

      await user.type(
        getPasswordInput(),
        "AnotherPassword",
      );

      expect(
        screen.queryByText(
          "Invalid username or password.",
        ),
      ).not.toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Session restoration and navigation
  // ------------------------------------------------

  describe("session restoration and navigation", () => {
    it("shows initial session restoration feedback", () => {
      renderLogin(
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
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Checking your session...",
      );

      expect(
        screen.queryByLabelText(
          /^Username\s*\*?$/,
        ),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("redirects an already authenticated user", async () => {
      renderLogin(
        makeAuthContext({
          state: {
            status: "authenticated",
            user: makeUser(),
          },
          isAuthenticated: true,
        }),
      );

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/dashboard",
        );
      });

      expect(
        screen.getByRole("status"),
      ).toHaveTextContent(
        "Opening your workspace...",
      );
    });

    it("waits for authentication operations to finish", async () => {
      const context = makeAuthContext({
        state: {
          status: "authenticated",
          user: makeUser(),
        },
        isAuthenticated: true,
        isBusy: true,
        operation: "logging-in",
      });

      const view = renderLogin(context);

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();

      view.updateContext({
        ...context,
        operation: "idle",
        isBusy: false,
      });

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/dashboard",
        );
      });
    });

    it("redirects after successful authentication state transition", async () => {
      const user = userEvent.setup();
      const context = makeAuthContext();

      const view = renderLogin(context);

      await fillCredentials(user);
      await user.click(getSubmitButton());

      expect(
        context.login,
      ).toHaveBeenCalledOnce();

      view.updateContext({
        ...context,
        state: {
          status: "authenticated",
          user: makeUser(),
        },
        isAuthenticated: true,
      });

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/dashboard",
        );
      });

      expect(
        screen.queryByLabelText(
          /^Password\s*\*?$/,
        ),
      ).not.toBeInTheDocument();
    });

    it("disables credential submission during a busy operation", () => {
      const context = makeAuthContext({
        isBusy: true,
        operation: "logging-in",
      });

      renderLogin(context);

      expect(
        getUsernameInput(),
      ).toBeDisabled();

      expect(
        getPasswordInput(),
      ).toBeDisabled();

      fireEvent.submit(getForm());

      expect(
        context.login,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Session recovery
  // ------------------------------------------------

  describe("session recovery", () => {
    function makeRecoveryContext(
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

    it("displays session recovery controls", () => {
      renderLogin(
        makeRecoveryContext(),
      );

      expect(
        screen.getByText(
          "Unable to verify session.",
        ),
      ).toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        getUsernameInput(),
      ).toBeDisabled();

      expect(
        getPasswordInput(),
      ).toBeDisabled();

      expect(
        getSubmitButton(),
      ).toBeDisabled();
    });

    it("prevents submission while recovery is required", () => {
      const context = makeRecoveryContext();

      renderLogin(context);

      fireEvent.submit(getForm());

      expect(
        context.login,
      ).not.toHaveBeenCalled();
    });

    it("requests session restoration", async () => {
      const user = userEvent.setup();
      const context = makeRecoveryContext();

      renderLogin(context);

      await user.click(
        getRecoveryButton(),
      );

      expect(
        context.restoreSession,
      ).toHaveBeenCalledOnce();
    });

    it("disables recovery controls while restoring", async () => {
      const user = userEvent.setup();
      const deferred = createDeferred();

      const restoreSession = vi.fn(
        () => deferred.promise,
      );

      renderLogin(
        makeRecoveryContext({
          restoreSession,
        }),
      );

      await user.click(
        getRecoveryButton(),
      );

      expect(
        screen.getByRole("button", {
          name: "Checking session...",
        }),
      ).toBeDisabled();

      expect(
        getUsernameInput(),
      ).toBeDisabled();

      expect(
        getPasswordInput(),
      ).toBeDisabled();

      expect(
        restoreSession,
      ).toHaveBeenCalledOnce();

      await act(async () => {
        deferred.resolve();
      });
    });

    it("displays recovery failure feedback", async () => {
      const user = userEvent.setup();

      const error = new Error(
        "Synthetic recovery failure",
      );

      renderLogin(
        makeRecoveryContext({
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
          getAuthErrorMessage(
            error,
            "restore-session",
          ),
        ),
      ).toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();
    });

    it("enables login after unauthenticated recovery", async () => {
      const user = userEvent.setup();
      const context = makeRecoveryContext();

      const view = renderLogin(context);

      await user.click(
        getRecoveryButton(),
      );

      view.updateContext({
        ...context,
        state: {
          status: "unauthenticated",
          user: null,
        },
      });

      expect(
        getUsernameInput(),
      ).toBeEnabled();

      expect(
        getPasswordInput(),
      ).toBeEnabled();

      expect(
        getSubmitButton(),
      ).toBeEnabled();

      expect(
        screen.queryByRole("button", {
          name: "Check session",
        }),
      ).not.toBeInTheDocument();
    });

    it("redirects after authenticated recovery", async () => {
      const user = userEvent.setup();
      const context = makeRecoveryContext();

      const view = renderLogin(context);

      await user.click(
        getRecoveryButton(),
      );

      view.updateContext({
        ...context,
        state: {
          status: "authenticated",
          user: makeUser(),
        },
        isAuthenticated: true,
      });

      await waitFor(() => {
        expect(
          replaceMock,
        ).toHaveBeenCalledWith(
          "/dashboard",
        );
      });
    });
  });
});
