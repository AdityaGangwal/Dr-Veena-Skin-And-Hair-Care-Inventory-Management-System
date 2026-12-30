
"use client";

import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
} from "react";

import { useRouter } from "next/navigation";

import {
  ArrowRight,
  ShieldCheck,
  UserRound,
  RefreshCw,
} from "lucide-react";

import { Input } from "@/components/ui/input";
import { PasswordInput } from "@/components/ui/password-input";
import { Button } from "@/components/ui/button";
import { Alert } from "@/components/ui/alert";
import { Spinner } from "@/components/ui/spinner";

import { useAuth } from "@/hooks/use-auth";

import {
  getAuthErrorMessage,
  isUnauthorizedError,
  isRateLimitError,
} from "@/lib/api/auth";

import {
  validateLogin,
  type LoginFieldErrors,
} from "@/lib/validation/login";

export function LoginForm() {
  const router = useRouter();
  const {
    state,
    operation,
    isAuthenticated,
    isLoading,
    isBusy,
    login,
    restoreSession,
  } = useAuth();

useEffect(() => {
  if (isAuthenticated && !isBusy) {
    router.replace("/dashboard");
  }
}, [isAuthenticated, isBusy, router]);


  // Credential state
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  // Validation and authentication feedback
  const [errors, setErrors] =
    useState<LoginFieldErrors>({});

  const [submitError, setSubmitError] =
    useState<string | null>(null);

  const [isSubmitting, setIsSubmitting] =
    useState(false);

  const [isRecovering, setIsRecovering] =
    useState(false);

  // Synchronous operation protection
  const operationLock = useRef(false);

  // Accessible field focus
  const usernameRef =
    useRef<HTMLInputElement>(null);

  const passwordRef =
    useRef<HTMLInputElement>(null);

  const isSigningIn =
    isSubmitting || operation === "logging-in";

  const requiresRecovery =
    state.status === "error";

  const controlsDisabled =
    isBusy ||
    isLoading ||
    isSubmitting ||
    isRecovering ||
    isAuthenticated ||
    requiresRecovery;

  function handleUsernameChange(value: string) {
    setUsername(value);
    setSubmitError(null);

    setErrors((previous) => ({
      ...previous,
      username: undefined,
    }));
  }

  function handlePasswordChange(value: string) {
    setPassword(value);
    setSubmitError(null);

    setErrors((previous) => ({
      ...previous,
      password: undefined,
    }));
  }

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    if (
      operationLock.current ||
      controlsDisabled
    ) {
      return;
    }

    setSubmitError(null);

    const result = validateLogin({
      username,
      password,
    });

    if (!result.success) {
      setErrors(result.errors);

      if (result.errors.username) {
        usernameRef.current?.focus();
      } else if (result.errors.password) {
        passwordRef.current?.focus();
      }

      return;
    }

    setErrors({});
    setUsername(result.data.username);

    operationLock.current = true;
    setIsSubmitting(true);

    // Remove the password from visible form state.
    // The validated request retains the original value.
    setPassword("");

    try {
      await login(result.data);
    } catch (error: unknown) {
      if (isUnauthorizedError(error)) {
        setSubmitError(
          "Invalid username or password.",
        );
      } else if (isRateLimitError(error)) {
        setSubmitError(
          getAuthErrorMessage(error, "login"),
        );
      } else {
        setSubmitError(
          getAuthErrorMessage(error, "login"),
        );
      }
    } finally {
      operationLock.current = false;
      setIsSubmitting(false);
    }
  }

  async function handleSessionRecovery() {
    if (
      operationLock.current ||
      isBusy ||
      isSubmitting ||
      isRecovering
    ) {
      return;
    }

    operationLock.current = true;

    setIsRecovering(true);
    setSubmitError(null);
    setPassword("");
    setErrors({});

    try {
      await restoreSession();
    } catch (error: unknown) {
      setSubmitError(
        getAuthErrorMessage(
          error,
          "restore-session",
        ),
      );
    } finally {
      operationLock.current = false;
      setIsRecovering(false);
    }
  }

  // Initial session restoration
  if (
    isLoading &&
    !isSigningIn &&
    !isRecovering
  ) {
    return (
      <div
        className="
          flex flex-col items-center
          justify-center gap-3 py-12
        "
      >
        <Spinner
          size="lg"
          decorative
          className="text-primary"
        />

        <p
          role="status"
          className="text-sm text-text-secondary"
        >
          Checking your session...
        </p>
      </div>
    );
  }

// Display transition feedback while navigating
// to the authenticated workspace.

 if (isAuthenticated) {
  return (
    <div
      className="
        flex flex-col items-center
        justify-center gap-3 py-12
      "
    >
      <Spinner
        size="lg"
        decorative
        className="text-primary"
      />

      <p
        role="status"
        className="text-sm text-text-secondary"
      >
        Opening your workspace...
      </p>
    </div>
  );
}

  const feedback =
    submitError ??
    (state.status === "error"
      ? state.error
      : null);

  return (
    <form
      noValidate
      onSubmit={handleSubmit}
      aria-busy={
        isSigningIn || isRecovering || undefined
      }
      className="flex flex-col gap-6"
    >
      {feedback && (
        <Alert
          variant="error"
          title="Unable to sign in"
        >
          {feedback}
        </Alert>
      )}

      {requiresRecovery && (
        <div className="flex flex-col gap-3">
          <p className="text-sm text-text-secondary">
            Check your session before attempting
            to sign in again.
          </p>

          <Button
            type="button"
            variant="outline"
            fullWidth
            loading={isRecovering}
            loadingText="Checking session..."
            disabled={isBusy || isSubmitting}
            leftIcon={
              <RefreshCw className="size-4" />
            }
            onClick={handleSessionRecovery}
          >
            Check session
          </Button>
        </div>
      )}

      <Input
        ref={usernameRef}
        id="login-username"
        name="username"
        label="Username"
        placeholder="Enter your username"
        autoComplete="username"
        autoCapitalize="none"
        spellCheck={false}
        required
        size="lg"
        value={username}
        error={errors.username}
        disabled={controlsDisabled}
        leftIcon={<UserRound />}
        onChange={(event) =>
          handleUsernameChange(event.target.value)
        }
      />

      <PasswordInput
        ref={passwordRef}
        id="login-password"
        name="password"
        label="Password"
        placeholder="Enter your password"
        autoComplete="current-password"
        required
        size="lg"
        value={password}
        error={errors.password}
        disabled={controlsDisabled}
        onChange={(event) =>
          handlePasswordChange(event.target.value)
        }
      />

      <Button
        type="submit"
        variant="primary"
        size="lg"
        fullWidth
        loading={isSigningIn}
        loadingText="Signing in..."
        disabled={controlsDisabled}
        rightIcon={
          <ArrowRight className="size-4" />
        }
        className="mt-1 justify-between"
      >
        Sign in to workspace
      </Button>

      <div
        className="
          flex items-center justify-center
          gap-2 text-xs text-text-secondary
        "
      >
        <ShieldCheck
          aria-hidden="true"
          className="size-4 text-primary"
        />

        <span>Authorized personnel only</span>
      </div>
    </form>
  );
}
