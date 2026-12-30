
import {
  useEffect,
  useState,
} from "react";

import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import {
  beforeEach,
  describe,
  expect,
  it,
  vi,
} from "vitest";

import { AuthProvider } from "@/contexts/auth-provider";
import { useAuth } from "@/hooks/use-auth";

import { LoginForm } from "@/components/auth/login-form";
import { AuthGuard } from "@/components/auth/auth-guard";
import DashboardView from "@/components/dashboard/dashboard-view";

import * as authApi from "@/lib/api/auth";
import { ApiError } from "@/lib/api/client";

import {
  makeUser,
  makeLoginResponse,
  makeCsrfResponse,
  makeMessageResponse,
} from "../../fixtures/auth";

// --------------------------------------------------
// Authentication API mocks
// --------------------------------------------------

vi.mock("@/lib/api/auth", async (importOriginal) => {
  const actual =
    await importOriginal<
      typeof import("@/lib/api/auth")
    >();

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
const login = vi.mocked(authApi.login);
const logout = vi.mocked(authApi.logout);
const logoutAll = vi.mocked(authApi.logoutAll);

// --------------------------------------------------
// Simulated Next.js navigation
// --------------------------------------------------

const {
  replaceMock,
  routerMock,
} = vi.hoisted(() => {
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
// Synthetic credentials
// --------------------------------------------------

const credentials = {
  username: "test_owner",
  password: "Synthetic Test Password!",
};

type TestRoute =
  | "/login"
  | "/dashboard";

// --------------------------------------------------
// Test application
// --------------------------------------------------

interface TestApplicationProps {
  initialRoute: TestRoute;
}

function TestApplication({
  initialRoute,
}: TestApplicationProps) {
  const [route, setRoute] =
    useState<TestRoute>(initialRoute);

  useEffect(() => {
    replaceMock.mockImplementation(
      (destination: string) => {
        if (
          destination !== "/login" &&
          destination !== "/dashboard"
        ) {
          throw new Error(
            `Unexpected test route: ${destination}`,
          );
        }

        setRoute(destination);
      },
    );

    return () => {
      replaceMock.mockReset();
    };
  }, []);

  return (
    <AuthProvider>
      {route === "/login" ? (
        <LoginForm />
      ) : (
        <AuthGuard>
          <DashboardView />
        </AuthGuard>
      )}

      <AuthenticationProbe />
    </AuthProvider>
  );
}

// --------------------------------------------------
// Authentication state observation
// --------------------------------------------------

function AuthenticationProbe() {
  const {
    state,
    operation,
    invalidateSession,
  } = useAuth();

  return (
    <div>
      <output data-testid="auth-state">
        {state.status}
      </output>

      <output data-testid="auth-operation">
        {operation}
      </output>

      <button
        type="button"
        onClick={invalidateSession}
      >
        Invalidate test session
      </button>
    </div>
  );
}

// --------------------------------------------------
// Test helpers
// --------------------------------------------------

function unauthorized() {
  return new ApiError(
    "Authentication required.",
    401,
  );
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

function getSignOutButton() {
  return screen.getByRole("button", {
    name: "Sign out",
  });
}

function getRecoveryButton() {
  return screen.getByRole("button", {
    name: "Check session",
  });
}

function queryDashboard() {
  return screen.queryByRole("heading", {
    name: "Welcome, Synthetic Test Owner.",
  });
}

async function expectAuthState(
  state: string,
  operation = "idle",
) {
  await waitFor(() => {
    expect(
      screen.getByTestId("auth-state"),
    ).toHaveTextContent(
      new RegExp(`^${state}$`),
    );

    expect(
      screen.getByTestId("auth-operation"),
    ).toHaveTextContent(
      new RegExp(`^${operation}$`),
    );
  });
}

async function expectLoginScreen() {
  await screen.findByRole("button", {
    name: "Sign in to workspace",
  });

  expect(
    getUsernameInput(),
  ).toBeEnabled();

  expect(
    getPasswordInput(),
  ).toBeEnabled();

  expect(
    queryDashboard(),
  ).not.toBeInTheDocument();
}

async function expectDashboard() {
  expect(
    await screen.findByRole("heading", {
      name: "Welcome, Synthetic Test Owner.",
    }),
  ).toBeInTheDocument();

  expect(
    screen.getByText(
      "You are signed in as Owner.",
    ),
  ).toBeInTheDocument();

  expect(
    getSignOutButton(),
  ).toBeEnabled();
}

async function startWithoutSession(
  initialRoute: TestRoute = "/login",
) {
  me.mockRejectedValueOnce(
    unauthorized(),
  );

  const view = render(
    <TestApplication
      initialRoute={initialRoute}
    />,
  );

  await expectAuthState(
    "unauthenticated",
  );

  await expectLoginScreen();

  return view;
}

async function startWithSession(
  initialRoute: TestRoute = "/dashboard",
) {
  const view = render(
    <TestApplication
      initialRoute={initialRoute}
    />,
  );

  await expectAuthState(
    "authenticated",
  );

  await expectDashboard();

  return view;
}

async function fillCredentials(
  user: ReturnType<typeof userEvent.setup>,
) {
  await user.type(
    getUsernameInput(),
    credentials.username,
  );

  await user.type(
    getPasswordInput(),
    credentials.password,
  );
}

async function submitCredentials(
  user: ReturnType<typeof userEvent.setup>,
) {
  await fillCredentials(user);

  await user.click(
    getSubmitButton(),
  );
}

function createDeferred<T>() {
  let resolve!: (value: T) => void;

  let reject!: (
    reason?: unknown,
  ) => void;

  const promise = new Promise<T>(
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
// Default API responses
// --------------------------------------------------

beforeEach(() => {
  vi.resetAllMocks();

  // Cross-tab behaviour is tested separately.
  vi.stubGlobal(
    "BroadcastChannel",
    undefined,
  );

  me.mockResolvedValue(
    makeUser(),
  );

  csrf.mockResolvedValue(
    makeCsrfResponse(),
  );

  login.mockResolvedValue(
    makeLoginResponse(),
  );

  logout.mockResolvedValue(
    makeMessageResponse(),
  );

  logoutAll.mockResolvedValue(
    makeMessageResponse(),
  );
});

// --------------------------------------------------
// Authentication lifecycle tests
// --------------------------------------------------

describe("Authentication lifecycle", () => {
  // ------------------------------------------------
  // Application startup
  // ------------------------------------------------

  describe("application startup", () => {
    it("displays login when no session exists", async () => {
      await startWithoutSession();

      expect(
        me,
      ).toHaveBeenCalledOnce();

      expect(
        csrf,
      ).not.toHaveBeenCalled();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();

      expect(
        login,
      ).not.toHaveBeenCalled();
    });

    it("restores an existing session from the login route", async () => {
      await startWithSession("/login");

      expect(
        me,
      ).toHaveBeenCalledTimes(2);

      expect(
        csrf,
      ).toHaveBeenCalledOnce();

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/dashboard",
      );

      expect(
        login,
      ).not.toHaveBeenCalled();
    });

    it("allows direct dashboard access with a valid session", async () => {
      await startWithSession();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();

      expect(
        me,
      ).toHaveBeenCalledTimes(2);

      expect(
        csrf,
      ).toHaveBeenCalledOnce();
    });

    it("redirects unauthorized dashboard access to login", async () => {
      await startWithoutSession(
        "/dashboard",
      );

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/login",
      );

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();
    });

    it("withholds protected content while initial verification is pending", async () => {
      const response = makeUser();

      const deferred =
        createDeferred<typeof response>();

      me.mockImplementationOnce(
        () => deferred.promise,
      );

      render(
        <TestApplication
          initialRoute="/dashboard"
        />,
      );

      expect(
        screen.getByText(
          "Checking your session...",
        ),
      ).toBeInTheDocument();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();

      await act(async () => {
        deferred.resolve(response);
      });

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();
    });
  });

  // ------------------------------------------------
  // Login lifecycle
  // ------------------------------------------------

  describe("login lifecycle", () => {
    it("authenticates and opens the dashboard after login", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      await submitCredentials(user);

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();

      expect(
        login,
      ).toHaveBeenCalledExactlyOnceWith(
        credentials,
      );

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/dashboard",
      );

      expect(
        screen.queryByLabelText(
          /^Password\s*\*?$/,
        ),
      ).not.toBeInTheDocument();
    });

    it("rejects invalid credentials without opening the dashboard", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      login.mockRejectedValueOnce(
        unauthorized(),
      );

      await submitCredentials(user);

      expect(
        await screen.findByText(
          "Invalid username or password.",
        ),
      ).toBeInTheDocument();

      await expectAuthState(
        "unauthenticated",
      );

      expect(
        getPasswordInput(),
      ).toHaveValue("");

      expect(
        getSubmitButton(),
      ).toBeEnabled();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("allows successful login after incorrect credentials", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      login.mockRejectedValueOnce(
        unauthorized(),
      );

      await submitCredentials(user);

      await screen.findByText(
        "Invalid username or password.",
      );

      await user.type(
        getPasswordInput(),
        credentials.password,
      );

      await user.click(
        getSubmitButton(),
      );

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();

      expect(
        login,
      ).toHaveBeenCalledTimes(2);
    });

    it("prevents duplicate login requests while authentication is pending", async () => {
      const user = userEvent.setup();

      const response =
        makeLoginResponse();

      const deferred =
        createDeferred<typeof response>();

      await startWithoutSession();

      login.mockImplementationOnce(
        () => deferred.promise,
      );

      await fillCredentials(user);

      const form =
        getUsernameInput().closest("form");

      if (!form) {
        throw new Error(
          "Login form was not found.",
        );
      }

      act(() => {
        fireEvent.submit(form);
        fireEvent.submit(form);
      });

      await expectAuthState(
        "unauthenticated",
        "logging-in",
      );

      expect(
        login,
      ).toHaveBeenCalledOnce();

      expect(
        getPasswordInput(),
      ).toHaveValue("");

      expect(
        getUsernameInput(),
      ).toBeDisabled();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      await act(async () => {
        deferred.resolve(response);
      });

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();
    });

    it("displays rate-limit feedback using the current recovery interface", async () => {
      const user = userEvent.setup();

      const error = new ApiError(
        "Too many requests.",
        429,
        60,
      );

      await startWithoutSession();

      login.mockRejectedValueOnce(
        error,
      );

      await submitCredentials(user);

      await expectAuthState(
        "error",
      );

      expect(
        screen.getByText(
          authApi.getAuthErrorMessage(
            error,
            "login",
          ),
        ),
      ).toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        getSubmitButton(),
      ).toBeDisabled();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("requires session recovery after an uncertain login failure", async () => {
      const user = userEvent.setup();

      const error = new Error(
        "Synthetic internal network failure",
      );

      await startWithoutSession();

      login.mockRejectedValueOnce(
        error,
      );

      await submitCredentials(user);

      await expectAuthState(
        "error",
      );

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
        screen.queryByText(
          error.message,
        ),
      ).not.toBeInTheDocument();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Login session recovery
  // ------------------------------------------------

  describe("login session recovery", () => {
    it("allows login again when recovery confirms no session", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      login.mockRejectedValueOnce(
        new Error(
          "Synthetic network failure",
        ),
      );

      await submitCredentials(user);

      await expectAuthState(
        "error",
      );

      me.mockRejectedValueOnce(
        unauthorized(),
      );

      await user.click(
        getRecoveryButton(),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        login,
      ).toHaveBeenCalledOnce();
    });

    it("opens the dashboard when recovery confirms an authenticated session", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      login.mockRejectedValueOnce(
        new Error(
          "Synthetic lost login response",
        ),
      );

      await submitCredentials(user);

      await expectAuthState(
        "error",
      );

      // Simulate a login that committed on the
      // server but whose response was lost.
      me.mockResolvedValue(
        makeUser(),
      );

      csrf.mockResolvedValue(
        makeCsrfResponse(),
      );

      await user.click(
        getRecoveryButton(),
      );

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();

      expect(
        login,
      ).toHaveBeenCalledOnce();
    });

    it("keeps login disabled when session recovery also fails", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      login.mockRejectedValueOnce(
        new Error(
          "Synthetic login failure",
        ),
      );

      await submitCredentials(user);

      await expectAuthState(
        "error",
      );

      me.mockRejectedValueOnce(
        new Error(
          "Synthetic restoration failure",
        ),
      );

      await user.click(
        getRecoveryButton(),
      );

      await expectAuthState(
        "error",
      );

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        getSubmitButton(),
      ).toBeDisabled();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();
    });
  });

  // ------------------------------------------------
  // Logout lifecycle
  // ------------------------------------------------

  describe("logout lifecycle", () => {
    it("logs out and redirects to login", async () => {
      const user = userEvent.setup();

      await startWithSession();

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        logout,
      ).toHaveBeenCalledExactlyOnceWith(
        makeCsrfResponse().csrf_token,
      );

      expect(
        logoutAll,
      ).not.toHaveBeenCalled();

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/login",
      );
    });

    it("uses the CSRF token returned by login for subsequent logout", async () => {
      const user = userEvent.setup();

      const token = "B".repeat(43);

      await startWithoutSession();

      login.mockResolvedValueOnce(
        makeLoginResponse({
          csrf_token: token,
        }),
      );

      await submitCredentials(user);

      await expectDashboard();

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        logout,
      ).toHaveBeenCalledExactlyOnceWith(
        token,
      );
    });

    it("withholds dashboard content while logout is pending", async () => {
      const user = userEvent.setup();

      const response =
        makeMessageResponse();

      const deferred =
        createDeferred<typeof response>();

      await startWithSession();

      logout.mockImplementationOnce(
        () => deferred.promise,
      );

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "loading",
        "logging-out",
      );

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      expect(
        screen.getByText(
          "Checking your session...",
        ),
      ).toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();

      await act(async () => {
        deferred.resolve(response);
      });

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();
    });

    it("prevents duplicate logout requests", async () => {
      const response =
        makeMessageResponse();

      const deferred =
        createDeferred<typeof response>();

      await startWithSession();

      logout.mockImplementationOnce(
        () => deferred.promise,
      );

      const button =
        getSignOutButton();

      act(() => {
        fireEvent.click(button);
        fireEvent.click(button);
      });

      expect(
        logout,
      ).toHaveBeenCalledOnce();

      await act(async () => {
        deferred.resolve(response);
      });

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();
    });

    it("returns to login when logout reports an expired session", async () => {
      const user = userEvent.setup();

      await startWithSession();

      logout.mockRejectedValueOnce(
        unauthorized(),
      );

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/login",
      );
    });

    it("displays protected-route recovery after an uncertain logout failure", async () => {
      const user = userEvent.setup();

      const error = new Error(
        "Synthetic internal logout failure",
      );

      await startWithSession();

      logout.mockRejectedValueOnce(
        error,
      );

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "error",
      );

      expect(
        screen.getByRole("heading", {
          name: "Session unavailable",
        }),
      ).toBeInTheDocument();

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      expect(
        screen.queryByText(
          error.message,
        ),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Protected session recovery
  // ------------------------------------------------

  describe("protected session recovery", () => {
    it("restores the dashboard if the session remains authenticated", async () => {
      const user = userEvent.setup();

      await startWithSession();

      logout.mockRejectedValueOnce(
        new Error(
          "Synthetic logout failure",
        ),
      );

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "error",
      );

      await user.click(
        getRecoveryButton(),
      );

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();

      expect(
        logout,
      ).toHaveBeenCalledOnce();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });

    it("redirects to login if recovery confirms the session ended", async () => {
      const user = userEvent.setup();

      await startWithSession();

      logout.mockRejectedValueOnce(
        new Error(
          "Synthetic lost logout response",
        ),
      );

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "error",
      );

      me.mockRejectedValueOnce(
        unauthorized(),
      );

      await user.click(
        getRecoveryButton(),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/login",
      );
    });

    it("withholds protected content when repeated recovery fails", async () => {
      const user = userEvent.setup();

      await startWithSession();

      logout.mockRejectedValueOnce(
        new Error(
          "Synthetic logout failure",
        ),
      );

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "error",
      );

      me.mockRejectedValueOnce(
        new Error(
          "Synthetic recovery failure",
        ),
      );

      await user.click(
        getRecoveryButton(),
      );

      await expectAuthState(
        "error",
      );

      expect(
        getRecoveryButton(),
      ).toBeEnabled();

      expect(
        queryDashboard(),
      ).not.toBeInTheDocument();

      expect(
        replaceMock,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Session invalidation
  // ------------------------------------------------

  describe("session invalidation", () => {
    it("removes protected content after local session invalidation", async () => {
      const user = userEvent.setup();

      await startWithSession();

      await user.click(
        screen.getByRole("button", {
          name: "Invalidate test session",
        }),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        replaceMock,
      ).toHaveBeenCalledWith(
        "/login",
      );

      expect(
        logout,
      ).not.toHaveBeenCalled();
    });
  });

  // ------------------------------------------------
  // Complete authentication journey
  // ------------------------------------------------

  describe("complete authentication journey", () => {
    it("supports login, logout and subsequent login within the same provider", async () => {
      const user = userEvent.setup();

      await startWithoutSession();

      await submitCredentials(user);

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();

      await user.click(
        getSignOutButton(),
      );

      await expectAuthState(
        "unauthenticated",
      );

      await expectLoginScreen();

      expect(
        getUsernameInput(),
      ).toHaveValue("");

      expect(
        getPasswordInput(),
      ).toHaveValue("");

      await submitCredentials(user);

      await expectAuthState(
        "authenticated",
      );

      await expectDashboard();

      expect(
        login,
      ).toHaveBeenCalledTimes(2);

      expect(
        logout,
      ).toHaveBeenCalledOnce();

      expect(
        replaceMock.mock.calls,
      ).toEqual([
        ["/dashboard"],
        ["/login"],
        ["/dashboard"],
      ]);
    });
  });
});
