
"use client";

import {
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { RefreshCw } from "lucide-react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/hooks/use-auth";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Spinner } from "@/components/ui/spinner";

interface AuthGuardProps {
  children: ReactNode;
}

/**
 * Controls access to protected client-side views.
 *
 * Backend authentication and authorization
 * remain the authoritative security boundary.
 */
export function AuthGuard({
  children,
}: AuthGuardProps) {
  const router = useRouter();

  const {
    state,
    isBusy,
    restoreSession,
  } = useAuth();

  const [isRecovering, setIsRecovering] =
    useState(false);

  const [recoveryError, setRecoveryError] =
    useState<string | null>(null);

  const recoveryLock = useRef(false);

  useEffect(() => {
    if (
      state.status === "unauthenticated" &&
      !isBusy
    ) {
      router.replace("/login");
    }
  }, [state.status, isBusy, router]);

  async function handleRecovery() {
    if (recoveryLock.current || isBusy) {
      return;
    }

    recoveryLock.current = true;
    setIsRecovering(true);
    setRecoveryError(null);

    try {
      await restoreSession();
    } catch {
      setRecoveryError(
        "Unable to check your session. Please try again.",
      );
    } finally {
      recoveryLock.current = false;
      setIsRecovering(false);
    }
  }

  if (
    state.status === "authenticated" &&
    !isBusy &&
    !isRecovering
  ) {
    return <>{children}</>;
  }

  if (
    state.status === "error" &&
    !isBusy &&
    !isRecovering
  ) {
    return (
      <main
        className="
          flex min-h-dvh items-center
          justify-center bg-canvas p-6
        "
      >
        <div
          className="
            flex w-full max-w-md
            flex-col gap-5
          "
        >
          <h1
            className="
              brand-heading text-3xl
              text-primary
            "
          >
            Session unavailable
          </h1>

          <Alert
            variant="error"
            title="Unable to verify your session"
          >
            {recoveryError ?? state.error}
          </Alert>

          <Button
            type="button"
            variant="outline"
            fullWidth
            leftIcon={
              <RefreshCw className="size-4" />
            }
            onClick={handleRecovery}
          >
            Check session
          </Button>
        </div>
      </main>
    );
  }

  return (
    <main
      className="
        flex min-h-dvh flex-col
        items-center justify-center
        gap-4 bg-canvas p-6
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
        {state.status === "unauthenticated" &&
        !isBusy
          ? "Redirecting to sign in..."
          : "Checking your session..."}
      </p>
    </main>
  );
}
