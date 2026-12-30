
import type { LoginRequest } from "@/types/auth";

export interface LoginFieldErrors {
  username?: string;
  password?: string;
}

export type LoginValidationResult =
  | {
      success: true;
      data: LoginRequest;
    }
  | {
      success: false;
      errors: LoginFieldErrors;
    };

const USERNAME_PATTERN =
  /^[a-z0-9][a-z0-9._-]{2,49}$/;

/**
 * Validates and normalizes login credentials.
 *
 * Passwords are never trimmed or normalized.
 * The backend remains the authoritative validator.
 */
export function validateLogin(
  credentials: LoginRequest,
): LoginValidationResult {
  const username = credentials.username
    .trim()
    .toLowerCase();

  const password = credentials.password;

  const errors: LoginFieldErrors = {};

  if (!username) {
    errors.username = "Please enter your username.";
  } else if (
    username.length < 3 ||
    username.length > 50
  ) {
    errors.username =
      "Username must contain 3–50 characters.";
  } else if (!USERNAME_PATTERN.test(username)) {
    errors.username =
      "Please enter a valid username.";
  }

  if (!password) {
    errors.password = "Please enter your password.";
  } else if (Array.from(password).length > 128) {
    errors.password =
      "Password cannot exceed 128 characters.";
  }

  if (errors.username || errors.password) {
    return {
      success: false,
      errors,
    };
  }

  return {
    success: true,
    data: {
      username,
      password,
    },
  };
}
