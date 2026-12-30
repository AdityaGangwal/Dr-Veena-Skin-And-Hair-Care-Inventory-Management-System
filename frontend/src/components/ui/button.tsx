
import type {
  ComponentPropsWithRef,
  ReactNode,
} from "react";

import { Spinner } from "@/components/ui/spinner";
import { cn } from "@/lib/utils/cn";

export type ButtonVariant =
  | "primary"
  | "secondary"
  | "outline"
  | "destructive"
  | "ghost";

export type ButtonSize =
  | "sm"
  | "md"
  | "lg"
  | "icon";

export interface ButtonProps
  extends ComponentPropsWithRef<"button"> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
  loadingText?: string;
  fullWidth?: boolean;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
}

const buttonVariants: Record<ButtonVariant, string> = {
  primary:
    "border-transparent bg-primary text-on-brand " +
    "hover:bg-primary-hover active:bg-primary-dark",

  secondary:
    "border-transparent bg-muted text-primary " +
    "hover:bg-sage/30 active:bg-sage/50",

  outline:
    "border-input-border bg-surface text-primary " +
    "hover:bg-muted active:bg-sage/30",

  destructive:
    "border-transparent bg-error text-white " +
    "hover:bg-red-800 active:bg-red-900",

  ghost:
    "border-transparent bg-transparent text-primary " +
    "hover:bg-muted active:bg-sage/30",
};

const buttonSizes: Record<ButtonSize, string> = {
  sm: "min-h-9 px-3 py-2 text-sm gap-1.5",
  md: "min-h-11 px-4 py-2.5 text-sm gap-2",
  lg: "min-h-12 px-6 py-3 text-base gap-2",
  icon: "size-11 shrink-0 p-0",
};

/**
 * Reusable application button.
 *
 * Loading automatically disables the native button.
 * Defaults to type="button" to prevent accidental
 * form submissions.
 */
export function Button({
  variant = "primary",
  size = "md",
  loading = false,
  loadingText,
  fullWidth = false,
  leftIcon,
  rightIcon,
  disabled = false,
  type = "button",
  className,
  children,
  ref,
  ...props
}: ButtonProps) {
  const isDisabled = disabled || loading;

  return (
    <button
      {...props}
      ref={ref}
      type={type}
      disabled={isDisabled}
      aria-busy={loading || undefined}
      className={cn(
        "inline-flex items-center justify-center",
        "rounded-ui-md border font-medium",
        "select-none transition-ui",
        "focus-visible:outline-2",
        "focus-visible:outline-offset-2",
        "focus-visible:outline-focus",
        "disabled:pointer-events-none",
        "disabled:opacity-50",
        buttonVariants[variant],
        buttonSizes[size],
        fullWidth && "w-full",
        className,
      )}
    >
      {loading ? (
        <Spinner
          size={size === "sm" ? "sm" : "md"}
          decorative
        />
      ) : (
        leftIcon && (
          <span
            aria-hidden="true"
            className="inline-flex shrink-0 items-center [&>svg]:size-4"
          >
            {leftIcon}
          </span>
        )
      )}

      {loading
        ? loadingText ?? children
        : children}

      {!loading && rightIcon && (
        <span
          aria-hidden="true"
          className="inline-flex shrink-0 items-center [&>svg]:size-4"
        >
          {rightIcon}
        </span>
      )}
    </button>
  );
}
