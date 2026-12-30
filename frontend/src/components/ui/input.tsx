
"use client";

import {
  useId,
  type ComponentPropsWithRef,
  type ReactNode,
} from "react";

import { cn } from "@/lib/utils/cn";

export type InputSize = "sm" | "md" | "lg";

export interface InputProps
  extends Omit<ComponentPropsWithRef<"input">, "size"> {
  label?: string;
  helperText?: string;
  error?: string;
  size?: InputSize;
  leftIcon?: ReactNode;
  rightIcon?: ReactNode;
  rightAction?: ReactNode;
  containerClassName?: string;
}

const inputSizes: Record<InputSize, string> = {
  sm: "min-h-9 px-3 py-2 text-sm",
  md: "min-h-11 px-3.5 py-2.5 text-sm",
  lg: "min-h-12 px-4 py-3 text-base",
};

/**
 * Reusable form input with accessible labels,
 * validation feedback, decorative icons
 * and optional interactive trailing actions.
 */
export function Input({
  id,
  label,
  helperText,
  error,
  size = "md",
  leftIcon,
  rightIcon,
  rightAction,
  containerClassName,
  className,
  type = "text",
  required = false,
  disabled = false,
  readOnly = false,
  ref,
  "aria-describedby": externalDescription,
  "aria-invalid": externalInvalid,
  ...props
}: InputProps) {
  const generatedId = useId();

  const inputId = id ?? generatedId;

  const helperId = `${inputId}-helper`;
  const errorId = `${inputId}-error`;

  const hasError = Boolean(error);

  const describedBy =
    [
      externalDescription,
      helperText ? helperId : undefined,
      hasError ? errorId : undefined,
    ]
      .filter(Boolean)
      .join(" ") || undefined;

  return (
    <div
      className={cn(
        "flex w-full flex-col gap-1.5",
        containerClassName,
      )}
    >
      {label && (
        <label
          htmlFor={inputId}
          className={cn(
            "text-sm font-medium text-text-primary",
            disabled && "opacity-60",
          )}
        >
          {label}

          {required && (
            <span
              aria-hidden="true"
              className="ml-1 text-error"
            >
              *
            </span>
          )}
        </label>
      )}

      <div className="relative">
        {leftIcon && (
          <span
            aria-hidden="true"
            className={cn(
              "pointer-events-none absolute inset-y-0",
              "left-3 flex items-center",
              "text-text-secondary [&>svg]:size-4",
            )}
          >
            {leftIcon}
          </span>
        )}

        <input
          {...props}
          ref={ref}
          id={inputId}
          type={type}
          required={required}
          disabled={disabled}
          readOnly={readOnly}
          aria-invalid={
            hasError ? true : externalInvalid
          }
          aria-describedby={describedBy}
          className={cn(
            "block w-full min-w-0",
            "rounded-ui-md border",
            "border-input-border bg-surface",
            "text-text-primary transition-ui",
            "placeholder:text-text-secondary",
            "focus:border-primary",
            "focus-visible:outline-2",
            "focus-visible:outline-offset-2",
            "focus-visible:outline-focus",
            "disabled:cursor-not-allowed",
            "disabled:bg-muted disabled:opacity-60",
            "read-only:bg-muted",
            inputSizes[size],
            leftIcon && "pl-10",
            rightAction
              ? "pr-14"
              : rightIcon && "pr-10",
            hasError &&
              "border-error focus:border-error " +
              "focus-visible:outline-error",
            className,
          )}
        />

        {rightAction ? (
          <div
            className={cn(
              "absolute inset-y-0 right-1",
              "flex items-center",
            )}
          >
            {rightAction}
          </div>
        ) : (
          rightIcon && (
            <span
              aria-hidden="true"
              className={cn(
                "pointer-events-none absolute inset-y-0",
                "right-3 flex items-center",
                "text-text-secondary [&>svg]:size-4",
              )}
            >
              {rightIcon}
            </span>
          )
        )}
      </div>

      {helperText && (
        <p
          id={helperId}
          className="text-xs text-text-secondary"
        >
          {helperText}
        </p>
      )}

      {hasError && (
        <p
          id={errorId}
          role="alert"
          className="text-xs font-medium text-error"
        >
          {error}
        </p>
      )}
    </div>
  );
}
