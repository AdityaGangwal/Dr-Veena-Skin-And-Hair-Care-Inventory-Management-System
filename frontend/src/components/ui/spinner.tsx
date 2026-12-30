
import { LoaderCircle } from "lucide-react";

import { cn } from "@/lib/utils/cn";

export type SpinnerSize = "sm" | "md" | "lg" | "xl";

export interface SpinnerProps {
  size?: SpinnerSize;
  className?: string;
  label?: string;
  decorative?: boolean;
}

const spinnerSizes: Record<SpinnerSize, string> = {
  sm: "size-4",
  md: "size-5",
  lg: "size-8",
  xl: "size-12",
};

/**
 * Reusable loading indicator.
 *
 * Uses an accessible status label by default.
 * Set decorative to true when surrounding text
 * already communicates the loading state.
 */
export function Spinner({
  size = "md",
  className,
  label = "Loading",
  decorative = false,
}: SpinnerProps) {
  return (
    <span
      role={decorative ? undefined : "status"}
      aria-hidden={decorative ? true : undefined}
      className={cn(
        "inline-flex shrink-0 items-center justify-center",
        className,
      )}
    >
      <LoaderCircle
        aria-hidden="true"
        focusable="false"
        className={cn(
          "animate-spin motion-reduce:animate-none",
          spinnerSizes[size],
        )}
      />

      {!decorative && (
        <span className="sr-only">{label}</span>
      )}
    </span>
  );
}
