
import { describe, expect, it } from "vitest";

import { validateLogin } from "@/lib/validation/login";

describe("validateLogin", () => {
  // 1
  it("accepts valid credentials", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "SyntheticPassword123",
      }),
    ).toEqual({
      success: true,
      data: {
        username: "test_owner",
        password: "SyntheticPassword123",
      },
    });
  });

  // 2
  it("normalizes the username", () => {
    expect(
      validateLogin({
        username: "  TEST_OWNER  ",
        password: "Synthetic123",
      }),
    ).toEqual({
      success: true,
      data: {
        username: "test_owner",
        password: "Synthetic123",
      },
    });
  });

  // 3
  it("preserves password whitespace", () => {
    const password = "  Synthetic123  ";

    expect(
      validateLogin({
        username: "test_owner",
        password,
      }),
    ).toEqual({
      success: true,
      data: {
        username: "test_owner",
        password,
      },
    });
  });

  // 4
  it("rejects an empty username", () => {
    expect(
      validateLogin({
        username: "",
        password: "Synthetic123",
      }),
    ).toEqual({
      success: false,
      errors: {
        username: "Please enter your username.",
      },
    });
  });

  // 5
  it("rejects a whitespace-only username", () => {
    expect(
      validateLogin({
        username: "   ",
        password: "Synthetic123",
      }),
    ).toEqual({
      success: false,
      errors: {
        username: "Please enter your username.",
      },
    });
  });

  // 6
  it("rejects a username shorter than three characters", () => {
    expect(
      validateLogin({
        username: "ab",
        password: "Synthetic123",
      }),
    ).toEqual({
      success: false,
      errors: {
        username:
          "Username must contain 3–50 characters.",
      },
    });
  });

  // 7
  it("rejects a username longer than 50 characters", () => {
    expect(
      validateLogin({
        username: "a".repeat(51),
        password: "Synthetic123",
      }),
    ).toEqual({
      success: false,
      errors: {
        username:
          "Username must contain 3–50 characters.",
      },
    });
  });

  // 8
  it("accepts a three-character username", () => {
    expect(
      validateLogin({
        username: "abc",
        password: "Synthetic123",
      }).success,
    ).toBe(true);
  });

  // 9
  it("accepts a 50-character username", () => {
    expect(
      validateLogin({
        username: "a".repeat(50),
        password: "Synthetic123",
      }).success,
    ).toBe(true);
  });

  // 10
  it("rejects invalid username characters", () => {
    expect(
      validateLogin({
        username: "owner@example.com",
        password: "Synthetic123",
      }),
    ).toEqual({
      success: false,
      errors: {
        username: "Please enter a valid username.",
      },
    });
  });

  // 11
  it("rejects usernames beginning with punctuation", () => {
    expect(
      validateLogin({
        username: "_owner",
        password: "Synthetic123",
      }).success,
    ).toBe(false);
  });

  // 12
  it("accepts supported username punctuation", () => {
    expect(
      validateLogin({
        username: "owner.test_1-2",
        password: "Synthetic123",
      }).success,
    ).toBe(true);
  });

  // 13
  it("rejects an empty password", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "",
      }),
    ).toEqual({
      success: false,
      errors: {
        password: "Please enter your password.",
      },
    });
  });

  // 14
  it("accepts legacy short passwords", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "a",
      }).success,
    ).toBe(true);
  });

  // 15
  it("accepts passwords of exactly 128 characters", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "a".repeat(128),
      }).success,
    ).toBe(true);
  });

  // 16
  it("rejects passwords longer than 128 characters", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "a".repeat(129),
      }),
    ).toEqual({
      success: false,
      errors: {
        password:
          "Password cannot exceed 128 characters.",
      },
    });
  });

  // 17
  it("counts Unicode password code points", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "😀".repeat(128),
      }).success,
    ).toBe(true);
  });

  // 18
  it("rejects passwords exceeding the Unicode limit", () => {
    expect(
      validateLogin({
        username: "test_owner",
        password: "😀".repeat(129),
      }).success,
    ).toBe(false);
  });

  // 19
  it("returns errors for both invalid fields", () => {
    expect(
      validateLogin({
        username: "",
        password: "",
      }),
    ).toEqual({
      success: false,
      errors: {
        username: "Please enter your username.",
        password: "Please enter your password.",
      },
    });
  });

  // 20
  it("does not modify the original credentials", () => {
    const credentials = {
      username: "  TEST_OWNER  ",
      password: " Synthetic123 ",
    };

    validateLogin(credentials);

    expect(credentials).toEqual({
      username: "  TEST_OWNER  ",
      password: " Synthetic123 ",
    });
  });
});
