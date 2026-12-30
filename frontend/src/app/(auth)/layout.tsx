
import type { ReactNode } from "react";
import { ShieldCheck } from "lucide-react";

import { AuthBrandPanel } from "@/components/auth/auth-brand-panel";

interface AuthLayoutProps {
  children: ReactNode;
}

export default function AuthLayout({
  children,
}: AuthLayoutProps) {
  return (
    <div
      className="
        min-h-dvh bg-canvas
        lg:grid lg:grid-cols-[minmax(0,44fr)_minmax(0,56fr)]
        lg:gap-4 lg:p-4
      "
    >
      <AuthBrandPanel />

      <main
        className="
          flex min-h-dvh min-w-0 flex-col
          px-6 py-6 sm:px-10
          lg:min-h-[calc(100dvh-2rem)]
          lg:px-8 lg:py-4
          xl:px-12
        "
      >
        {/* Mobile business identity */}
        <div
          className="
            mb-8 flex items-center gap-3
            border-b border-border pb-6
            lg:hidden
          "
        >
          <div
            aria-hidden="true"
            className="
              flex size-12 shrink-0
              items-center justify-center
              rounded-ui-md bg-primary
              font-brand text-2xl text-gold-light
            "
          >
            V
          </div>

          <div>
            <p className="font-brand text-lg text-primary">
              Dr. Veena&apos;s
            </p>

            <p
              className="
                text-[10px] font-medium
                tracking-wider text-text-secondary
                uppercase
              "
            >
              Skin &amp; Hair Care
            </p>
          </div>
        </div>

        {/* Workspace header */}
        <header
          className="
            flex flex-wrap items-center
            justify-between gap-3
          "
        >
          <p
            className="
              text-[10px] font-semibold
              tracking-[0.16em] text-primary
              uppercase
            "
          >
            Veena Business OS
          </p>

          <div
            className="
              flex items-center gap-1.5
              text-xs text-text-secondary
            "
          >
            <ShieldCheck
              aria-hidden="true"
              className="size-4 text-primary"
            />

            Private access
          </div>
        </header>

        {/* Authentication content */}
        <div
          className="
            flex flex-1 items-center
            justify-center py-12
          "
        >
          <div className="w-full max-w-md">
            {children}
          </div>
        </div>

        {/* Shared authentication footer */}
<footer
  className="
    text-center text-xs
    leading-relaxed text-text-secondary
  "
>
  <p>
    © 2026 Dr. Veena&apos;s Skin &amp; Hair Care
  </p>

  <p className="mt-1">
    Internal business management workspace
  </p>
</footer>
      </main>
    </div>
  );
}
