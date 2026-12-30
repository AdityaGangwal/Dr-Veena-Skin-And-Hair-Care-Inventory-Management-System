
"use client";

import {
  useRef,
  useState,
} from "react";

import {
  Boxes,
  ShoppingBag,
  Wallet,
  ShieldCheck,
  LogOut,
} from "lucide-react";

import { useAuth } from "@/hooks/use-auth";
import { Button } from "@/components/ui/button";
import { Alert } from "@/components/ui/alert";

const modules = [
  {
    name: "Inventory",
    description:
      "Manage products, stock and raw materials.",
    icon: Boxes,
  },
  {
    name: "Sales",
    description:
      "Manage orders and customer transactions.",
    icon: ShoppingBag,
  },
  {
    name: "Finance",
    description:
      "Monitor expenses, revenue and payments.",
    icon: Wallet,
  },
];

export default function DashboardPage() {
  const {
    state,
    isBusy,
    logout,
  } = useAuth();

  const [logoutError, setLogoutError] =
    useState<string | null>(null);

  const logoutLock = useRef(false);

  async function handleLogout() {
    if (logoutLock.current || isBusy) {
      return;
    }

    logoutLock.current = true;
    setLogoutError(null);

    try {
      await logout();
    } catch {
      setLogoutError(
        "Unable to complete sign out. Please check your session.",
      );
    } finally {
      logoutLock.current = false;
    }
  }

  if (state.status !== "authenticated") {
    return null;
  }

  const user = state.user;

  return (
    <main className="min-h-dvh bg-canvas">
      <header
        className="
          border-b border-border
          bg-surface px-6 py-4
          lg:px-12
        "
      >
        <div
          className="
            mx-auto flex max-w-7xl
            flex-wrap items-center
            justify-between gap-4
          "
        >
          <div className="flex items-center gap-3">
            <div
              aria-hidden="true"
              className="
                flex size-11 items-center
                justify-center rounded-ui-md
                bg-primary font-brand
                text-2xl text-gold-light
              "
            >
              V
            </div>

            <div>
              <p className="font-brand text-lg text-primary">
                Veena Business OS
              </p>

              <p className="text-xs text-text-secondary">
                Internal business workspace
              </p>
            </div>
          </div>

          <Button
            type="button"
            variant="outline"
            disabled={isBusy}
            leftIcon={
              <LogOut className="size-4" />
            }
            onClick={handleLogout}
          >
            Sign out
          </Button>
        </div>
      </header>

      <div
        className="
          mx-auto max-w-7xl
          px-6 py-10 lg:px-12
        "
      >
        {logoutError && (
          <div className="mb-6">
            <Alert
              variant="error"
              title="Sign out unsuccessful"
            >
              {logoutError}
            </Alert>
          </div>
        )}

        <div
          className="
            mb-8 flex flex-wrap
            items-center gap-2
            text-sm text-success
          "
        >
          <ShieldCheck
            aria-hidden="true"
            className="size-4"
          />

          <span>Authenticated workspace</span>
        </div>

        <h1
          className="
            brand-heading break-words
            text-4xl text-primary
            sm:text-5xl
          "
        >
          Welcome, {user.full_name}.
        </h1>

        <p
          className="
            mt-3 text-sm
            text-text-secondary
          "
        >
          You are signed in as {user.role.name}.
        </p>

        <div
          className="
            mt-10 grid gap-5
            md:grid-cols-3
          "
        >
          {modules.map(
            ({ name, description, icon: Icon }) => (
              <section
                key={name}
                className="
                  rounded-ui-lg border
                  border-border bg-surface
                  p-6 shadow-ui-sm
                "
              >
                <div
                  className="
                    mb-5 flex size-12
                    items-center justify-center
                    rounded-ui-md bg-muted
                    text-primary
                  "
                >
                  <Icon
                    aria-hidden="true"
                    className="size-6"
                  />
                </div>

                <h2
                  className="
                    font-brand text-xl
                    text-primary
                  "
                >
                  {name}
                </h2>

                <p
                  className="
                    mt-2 text-sm
                    leading-relaxed
                    text-text-secondary
                  "
                >
                  {description}
                </p>

                <p
                  className="
                    mt-5 text-xs
                    font-medium
                    text-text-secondary
                  "
                >
                  Coming in a future phase
                </p>
              </section>
            ),
          )}
        </div>

        <div className="mt-8">
          <Alert
            variant="info"
            title="Development workspace"
          >
            Authentication is active. Business
            modules and dashboard analytics
            will be implemented in upcoming
            development phases.
          </Alert>
        </div>
      </div>
    </main>
  );
}
