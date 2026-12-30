
import { createRef, useState } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { PasswordInput } from "@/components/ui/password-input";

describe("PasswordInput", () => {
  // 1
  it("renders a masked password field by default", () => {
    render(<PasswordInput />);

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "password");
  });

  // 2
  it("renders an accessible visibility button", () => {
    render(<PasswordInput />);

    expect(
      screen.getByRole("button", {
        name: "Show password",
      }),
    ).toBeInTheDocument();
  });

  // 3
  it("reveals the password when toggled", async () => {
    const user = userEvent.setup();

    render(<PasswordInput />);

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "text");

    expect(
      screen.getByRole("button", {
        name: "Hide password",
      }),
    ).toBeInTheDocument();
  });

  // 4
  it("hides the password again when toggled", async () => {
    const user = userEvent.setup();

    render(<PasswordInput />);

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    await user.click(
      screen.getByRole("button", {
        name: "Hide password",
      }),
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "password");
  });

  // 5
  it("preserves the password across visibility changes", async () => {
    const user = userEvent.setup();

    render(
      <PasswordInput defaultValue="SyntheticPassword123" />,
    );

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveValue("SyntheticPassword123");

    await user.click(
      screen.getByRole("button", {
        name: "Hide password",
      }),
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveValue("SyntheticPassword123");
  });

  // 6
  it("defaults to current-password autocomplete", () => {
    render(<PasswordInput />);

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute(
      "autocomplete",
      "current-password",
    );
  });

  // 7
  it("supports new-password autocomplete", () => {
    render(
      <PasswordInput autoComplete="new-password" />,
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute(
      "autocomplete",
      "new-password",
    );
  });

  // 8
  it("supports a custom field label", () => {
    render(
      <PasswordInput label="Confirm password" />,
    );

    expect(
      screen.getByLabelText("Confirm password"),
    ).toBeInTheDocument();
  });

  // 9
  it("disables both the input and toggle", () => {
    render(<PasswordInput disabled />);

    expect(
      screen.getByLabelText("Password"),
    ).toBeDisabled();

    expect(
      screen.getByRole("button", {
        name: "Show password",
      }),
    ).toBeDisabled();
  });

  // 10
  it("does not reveal a disabled password", async () => {
    const user = userEvent.setup();

    render(<PasswordInput disabled />);

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "password");
  });

 // 11
it("supports required password fields", () => {
  render(<PasswordInput required />);

  const input = screen.getByLabelText(/^Password\s*\*?$/);

  expect(input).toBeRequired();
  expect(input).toHaveAccessibleName("Password");
});

  // 12
  it("renders validation errors", () => {
    render(
      <PasswordInput error="Password is required." />,
    );

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Password is required.",
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("aria-invalid", "true");
  });

  // 13
  it("supports accessible helper text", () => {
    render(
      <PasswordInput helperText="Enter your account password." />,
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAccessibleDescription(
      "Enter your account password.",
    );
  });

  // 14
  it("does not submit the surrounding form", async () => {
    const user = userEvent.setup();

    const onSubmit = vi.fn(
      (event: React.FormEvent) => {
        event.preventDefault();
      },
    );

    render(
      <form onSubmit={onSubmit}>
        <PasswordInput />
      </form>,
    );

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    expect(onSubmit).not.toHaveBeenCalled();
  });

  // 15
  it("supports keyboard visibility toggling", async () => {
    const user = userEvent.setup();

    render(<PasswordInput />);

    await user.tab();

    expect(
      screen.getByLabelText("Password"),
    ).toHaveFocus();

    await user.tab();

    expect(
      screen.getByRole("button", {
        name: "Show password",
      }),
    ).toHaveFocus();

    await user.keyboard("{Enter}");

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "text");

    await user.keyboard(" ");

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "password");
  });

  // 16
  it("supports React 19 refs", () => {
    const ref = createRef<HTMLInputElement>();

    render(<PasswordInput ref={ref} />);

    expect(ref.current).toBe(
      screen.getByLabelText("Password"),
    );
  });

  // 17
  it("supports controlled password values", async () => {
    const user = userEvent.setup();

    function ControlledPassword() {
      const [value, setValue] = useState("");

      return (
        <PasswordInput
          value={value}
          onChange={(event) =>
            setValue(event.target.value)
          }
        />
      );
    }

    render(<ControlledPassword />);

    await user.type(
      screen.getByLabelText("Password"),
      "Synthetic123",
    );

    expect(
      screen.getByLabelText("Password"),
    ).toHaveValue("Synthetic123");
  });

  // 18
  it("supports read-only password fields", async () => {
    const user = userEvent.setup();

    render(
      <PasswordInput
        readOnly
        defaultValue="Synthetic123"
      />,
    );

    const input = screen.getByLabelText("Password");

    expect(input).toHaveAttribute("readonly");

    await user.type(input, "modified");

    expect(input).toHaveValue("Synthetic123");

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    expect(input).toHaveAttribute("type", "text");
  });

  // 19
  it("forwards native input attributes", () => {
    render(
      <PasswordInput
        id="account-password"
        name="password"
        maxLength={128}
      />,
    );

    const input = screen.getByLabelText("Password");

    expect(input).toHaveAttribute(
      "id",
      "account-password",
    );

    expect(input).toHaveAttribute("name", "password");

    expect(input).toHaveAttribute(
      "maxlength",
      "128",
    );
  });

  // 20
  it("supports small size", () => {
    render(<PasswordInput size="sm" />);

    expect(
      screen.getByLabelText("Password"),
    ).toHaveClass("min-h-9");

    expect(screen.getByRole("button")).toHaveClass(
      "size-8",
    );
  });

  // 21
  it("supports medium size", () => {
    render(<PasswordInput size="md" />);

    expect(
      screen.getByLabelText("Password"),
    ).toHaveClass("min-h-11");

    expect(screen.getByRole("button")).toHaveClass(
      "size-10",
    );
  });

  // 22
  it("supports large size", () => {
    render(<PasswordInput size="lg" />);

    expect(
      screen.getByLabelText("Password"),
    ).toHaveClass("min-h-12");

    expect(screen.getByRole("button")).toHaveClass(
      "size-11",
    );
  });

  // 23
  it("supports a custom leading icon", () => {
    render(
      <PasswordInput
        leftIcon={<svg data-testid="custom-icon" />}
      />,
    );

    expect(
      screen.getByTestId("custom-icon"),
    ).toBeInTheDocument();
  });

  // 24
  it("maintains independent visibility for multiple fields", async () => {
    const user = userEvent.setup();

    render(
      <>
        <PasswordInput label="Current password" />
        <PasswordInput label="New password" />
      </>,
    );

    const buttons = screen.getAllByRole("button", {
      name: "Show password",
    });

    await user.click(buttons[0]);

    expect(
      screen.getByLabelText("Current password"),
    ).toHaveAttribute("type", "text");

    expect(
      screen.getByLabelText("New password"),
    ).toHaveAttribute("type", "password");
  });

  // 25
  it("hides the toggle icon from assistive technology", () => {
    render(<PasswordInput />);

    const icon = screen
      .getByRole("button")
      .querySelector("svg");

    expect(icon).toHaveAttribute("aria-hidden", "true");
    expect(icon).toHaveAttribute("focusable", "false");
  });

  // 26
  it("starts masked after being unmounted and remounted", async () => {
    const user = userEvent.setup();

    const { unmount } = render(<PasswordInput />);

    await user.click(
      screen.getByRole("button", {
        name: "Show password",
      }),
    );

    unmount();

    render(<PasswordInput />);

    expect(
      screen.getByLabelText("Password"),
    ).toHaveAttribute("type", "password");
  });
});
