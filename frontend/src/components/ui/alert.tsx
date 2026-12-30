
import type {
  ComponentPropsWithRef,
} from "react";

import {
  CircleCheck,
  CircleAlert,
  TriangleAlert,
  Info,
  X,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils/cn";

export type AlertVariant =
  | "success"
  | "warning"
  | "error"
  | "info";

export interface AlertProps
  extends ComponentPropsWithRef<"div"> {
  variant?: AlertVariant;
  title?: string;
  onDismiss?: () => void;
  dismissLabel?: string;
  showIcon?: boolean;
}

interface AlertConfiguration {
  icon: LucideIcon;
  className: string;
  role: "alert" | "status";
}

const alertVariants: Record<
  AlertVariant,
  AlertConfiguration
> = {
  success: {
    icon: CircleCheck,
    className:
      "border-success/25 bg-success-soft text-success",
    role: "status",
  },

  warning: {
    icon: TriangleAlert,
    className:
      "border-warning/25 bg-warning-soft text-warning",
    role: "status",
  },

  error: {
    icon: CircleAlert,
    className:
      "border-error/25 bg-error-soft text-error",
    role: "alert",
  },

  info: {
    icon: Info,
    className:
      "border-info/25 bg-info-soft text-info",
    role: "status",
  },
};

/**
 * Reusable feedback component.
 *
 * Errors are announced assertively by default.
 * Other messages use polite status announcements.
 *
 * Dismissal is controlled by the parent component.
 */
export function Alert({
  variant = "info",
  title,
  children,
  onDismiss,
  dismissLabel = "Dismiss notification",
  showIcon = true,
  className,
  role,
  ref,
  ...props
}: AlertProps) {
  const configuration = alertVariants[variant];
  const AlertIcon = configuration.icon;

  return (
    <div
      {...props}
      ref={ref}
      className={cn(
        "flex w-full items-start gap-3",
        "rounded-ui-md border p-3.5",
        configuration.className,
        className,
      )}
    >
      {showIcon && (
        <AlertIcon
          aria-hidden="true"
          focusable="false"
          className="mt-0.5 size-5 shrink-0"
        />
      )}

      <div
        role={role ?? configuration.role}
        className="min-w-0 flex-1"
      >
        {title && (
          <p className="text-sm font-semibold">
            {title}
          </p>
        )}

        <div
          className={cn(
            "break-words text-sm leading-relaxed",
            title && "mt-1",
          )}
        >
          {children}
        </div>
      </div>

      {onDismiss && (
        <button
          type="button"
          aria-label={dismissLabel}
          onClick={onDismiss}
          className={cn(
            "inline-flex size-8 shrink-0",
            "items-center justify-center",
            "rounded-ui-sm transition-ui",
            "hover:bg-black/5",
            "focus-visible:outline-2",
            "focus-visible:outline-offset-2",
            "focus-visible:outline-current",
          )}
        >
          <X
            aria-hidden="true"
            focusable="false"
            className="size-4"
          />
        </button>
      )}
    </div>
  );
}
