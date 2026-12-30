
"use client";

import { useState } from "react";
import { Eye, EyeOff, LockKeyhole } from "lucide-react";

import {
  Input,
  type InputProps,
} from "@/components/ui/input";

import { cn } from "@/lib/utils/cn";

export type PasswordInputProps = Omit<
  InputProps,
  "type" | "rightIcon" | "rightAction"
>;

/**
 * Password field with accessible visibility controls.
 *
 * Password values remain managed by the caller or
 * the native input. Only visibility is stored locally.
 */
export function PasswordInput({
  label = "Password",
  autoComplete = "current-password",
  disabled = false,
  leftIcon = <LockKeyhole />,
  size = "md",
  ref,
  ...props
}: PasswordInputProps) {
  const [isVisible, setIsVisible] = useState(false);

  const toggleLabel = isVisible
    ? "Hide password"
    : "Show password";

  return (
    <Input
      {...props}
      ref={ref}
      label={label}
      size={size}
      type={isVisible ? "text" : "password"}
      autoComplete={autoComplete}
      disabled={disabled}
      leftIcon={leftIcon}
      rightAction={
        <button
          type="button"
          disabled={disabled}
          aria-label={toggleLabel}
          title={toggleLabel}
          onClick={() =>
            setIsVisible((previous) => !previous)
          }
          className={cn(
            "inline-flex items-center justify-center",
            "rounded-ui-sm text-text-secondary",
            "transition-ui hover:bg-muted",
            "hover:text-primary",
            "focus-visible:outline-2",
            "focus-visible:outline-offset-1",
            "focus-visible:outline-focus",
            "disabled:cursor-not-allowed",
            "disabled:opacity-50",
            size === "sm"
              ? "size-8"
              : size === "lg"
                ? "size-11"
                : "size-10",
          )}
        >
          {isVisible ? (
            <EyeOff
              className="size-4"
              aria-hidden="true"
              focusable="false"
            />
          ) : (
            <Eye
              className="size-4"
              aria-hidden="true"
              focusable="false"
            />
          )}
        </button>
      }
    />
  );
}
