
import { createRef, useState } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import {
  Input,
  type InputSize,
} from "@/components/ui/input";

describe("Input", () => {
  it("renders an input field", () => {
    render(<Input />);

    expect(
      screen.getByRole("textbox"),
    ).toBeInTheDocument();
  });

  it("defaults to text input", () => {
    render(<Input />);

    expect(screen.getByRole("textbox")).toHaveAttribute(
      "type",
      "text",
    );
  });

  it("renders an accessible label", () => {
    render(<Input label="Username" />);

    expect(
      screen.getByRole("textbox", { name: "Username" }),
    ).toBeInTheDocument();
  });

  it("associates the label with the generated ID", () => {
    render(<Input label="Username" />);

    const input = screen.getByRole("textbox");
    const label = screen.getByText("Username");

    expect(input.id).not.toBe("");
    expect(label).toHaveAttribute("for", input.id);
  });

  it("supports an explicit ID", () => {
    render(
      <Input id="username" label="Username" />,
    );

    expect(screen.getByRole("textbox")).toHaveAttribute(
      "id",
      "username",
    );

    expect(screen.getByText("Username")).toHaveAttribute(
      "for",
      "username",
    );
  });

  it("generates unique IDs for multiple inputs", () => {
    render(
      <>
        <Input label="First name" />
        <Input label="Last name" />
      </>,
    );

    const first = screen.getByRole("textbox", {
      name: "First name",
    });

    const second = screen.getByRole("textbox", {
      name: "Last name",
    });

    expect(first.id).not.toBe(second.id);
  });

  it("focuses the input when its label is clicked", async () => {
    const user = userEvent.setup();

    render(<Input label="Username" />);

    await user.click(screen.getByText("Username"));

    expect(screen.getByRole("textbox")).toHaveFocus();
  });

  it("supports a placeholder", () => {
    render(
      <Input placeholder="Enter your username" />,
    );

    expect(
      screen.getByPlaceholderText("Enter your username"),
    ).toBeInTheDocument();
  });

  it("uses medium size by default", () => {
    render(<Input />);

    expect(screen.getByRole("textbox")).toHaveClass(
      "min-h-11",
    );
  });

  it.each<[InputSize, string]>([
    ["sm", "min-h-9"],
    ["md", "min-h-11"],
    ["lg", "min-h-12"],
  ])("renders the %s size", (size, expected) => {
    render(<Input size={size} />);

    expect(screen.getByRole("textbox")).toHaveClass(
      expected,
    );
  });

  it("supports required fields", () => {
    render(<Input label="Username" required />);

    expect(screen.getByRole("textbox")).toBeRequired();
    expect(screen.getByText("*")).toHaveAttribute(
      "aria-hidden",
      "true",
    );
  });

  it("does not require optional fields", () => {
    render(<Input label="Username" />);

    expect(
      screen.getByRole("textbox"),
    ).not.toBeRequired();

    expect(
      screen.queryByText("*"),
    ).not.toBeInTheDocument();
  });

  it("renders helper text", () => {
    render(
      <Input helperText="Enter your account username." />,
    );

    expect(
      screen.getByText("Enter your account username."),
    ).toBeInTheDocument();
  });

  it("associates helper text with the input", () => {
    render(
      <Input helperText="Enter your account username." />,
    );

    const input = screen.getByRole("textbox");

    expect(input).toHaveAccessibleDescription(
      "Enter your account username.",
    );
  });

  it("renders an accessible error message", () => {
    render(<Input error="Username is required." />);

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Username is required.",
    );
  });

  it("marks an input with an error as invalid", () => {
    render(<Input error="Invalid username." />);

    expect(screen.getByRole("textbox")).toHaveAttribute(
      "aria-invalid",
      "true",
    );
  });

  it("applies error styling", () => {
    render(<Input error="Invalid username." />);

    expect(screen.getByRole("textbox")).toHaveClass(
      "border-error",
      "focus:border-error",
    );
  });

  it("associates error text with the input", () => {
    render(<Input error="Invalid username." />);

    expect(
      screen.getByRole("textbox"),
    ).toHaveAccessibleDescription("Invalid username.");
  });

  it("supports helper and error text together", () => {
    render(
      <Input
        helperText="Use at least 3 characters."
        error="Username is too short."
      />,
    );

    expect(
      screen.getByRole("textbox"),
    ).toHaveAccessibleDescription(
      "Use at least 3 characters. Username is too short.",
    );
  });

  it("does not mark a normal input as invalid", () => {
    render(<Input />);

    expect(screen.getByRole("textbox")).not.toHaveAttribute(
      "aria-invalid",
    );

    expect(
      screen.queryByRole("alert"),
    ).not.toBeInTheDocument();
  });

  it("supports externally supplied invalid state", () => {
    render(<Input aria-invalid="true" />);

    expect(screen.getByRole("textbox")).toHaveAttribute(
      "aria-invalid",
      "true",
    );
  });

  it("prioritizes an error over external invalid state", () => {
    render(
      <Input
        aria-invalid={false}
        error="Invalid value."
      />,
    );

    expect(screen.getByRole("textbox")).toHaveAttribute(
      "aria-invalid",
      "true",
    );
  });

  it("preserves external accessible descriptions", () => {
    render(
      <>
        <p id="external-help">External instructions.</p>

        <Input
          aria-describedby="external-help"
          helperText="Internal instructions."
        />
      </>,
    );

    expect(
      screen.getByRole("textbox"),
    ).toHaveAccessibleDescription(
      "External instructions. Internal instructions.",
    );
  });

  it("supports disabled fields", () => {
    render(<Input disabled />);

    expect(screen.getByRole("textbox")).toBeDisabled();
  });

  it("prevents typing into disabled fields", async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();

    render(
      <Input disabled onChange={onChange} />,
    );

    await user.type(screen.getByRole("textbox"), "test");

    expect(onChange).not.toHaveBeenCalled();
    expect(screen.getByRole("textbox")).toHaveValue("");
  });

  it("supports read-only fields", () => {
    render(
      <Input readOnly value="VNA-001" />,
    );

    expect(screen.getByRole("textbox")).toHaveAttribute(
      "readonly",
    );

    expect(screen.getByRole("textbox")).toHaveValue(
      "VNA-001",
    );
  });

  it("prevents editing read-only fields", async () => {
    const user = userEvent.setup();

    render(
      <Input readOnly defaultValue="VNA-001" />,
    );

    await user.type(
      screen.getByRole("textbox"),
      "modified",
    );

    expect(screen.getByRole("textbox")).toHaveValue(
      "VNA-001",
    );
  });

  it("allows read-only fields to receive focus", async () => {
    const user = userEvent.setup();

    render(<Input readOnly value="VNA-001" />);

    await user.tab();

    expect(screen.getByRole("textbox")).toHaveFocus();
  });

  it("supports leading icons", () => {
    render(
      <Input leftIcon={<svg data-testid="left-icon" />} />,
    );

    expect(
      screen.getByTestId("left-icon"),
    ).toBeInTheDocument();

    expect(screen.getByRole("textbox")).toHaveClass(
      "pl-10",
    );
  });

  it("supports trailing icons", () => {
    render(
      <Input rightIcon={<svg data-testid="right-icon" />} />,
    );

    expect(
      screen.getByTestId("right-icon"),
    ).toBeInTheDocument();

    expect(screen.getByRole("textbox")).toHaveClass(
      "pr-10",
    );
  });

  it("hides decorative icons from assistive technology", () => {
    render(
      <Input
        leftIcon={<svg data-testid="left-icon" />}
        rightIcon={<svg data-testid="right-icon" />}
      />,
    );

    expect(
      screen.getByTestId("left-icon").parentElement,
    ).toHaveAttribute("aria-hidden", "true");

    expect(
      screen.getByTestId("right-icon").parentElement,
    ).toHaveAttribute("aria-hidden", "true");
  });

  it("supports custom input classes", () => {
    render(<Input className="tracking-wide" />);

    expect(screen.getByRole("textbox")).toHaveClass(
      "tracking-wide",
    );
  });

  it("supports custom container classes", () => {
    const { container } = render(
      <Input containerClassName="max-w-md" />,
    );

    expect(container.firstElementChild).toHaveClass(
      "max-w-md",
    );
  });

  it("supports React 19 refs", () => {
    const ref = createRef<HTMLInputElement>();

    render(<Input ref={ref} />);

    expect(ref.current).toBe(
      screen.getByRole("textbox"),
    );
  });

  it("supports uncontrolled inputs", async () => {
    const user = userEvent.setup();

    render(<Input defaultValue="Veena" />);

    await user.type(
      screen.getByRole("textbox"),
      " Business",
    );

    expect(screen.getByRole("textbox")).toHaveValue(
      "Veena Business",
    );
  });

  it("supports controlled inputs", async () => {
    const user = userEvent.setup();

    function ControlledInput() {
      const [value, setValue] = useState("");

      return (
        <Input
          value={value}
          onChange={(event) =>
            setValue(event.target.value)
          }
        />
      );
    }

    render(<ControlledInput />);

    await user.type(
      screen.getByRole("textbox"),
      "owner",
    );

    expect(screen.getByRole("textbox")).toHaveValue(
      "owner",
    );
  });

  it("forwards native input attributes", () => {
    render(
      <Input
        name="username"
        autoComplete="username"
        maxLength={50}
        spellCheck={false}
      />,
    );

    const input = screen.getByRole("textbox");

    expect(input).toHaveAttribute("name", "username");
    expect(input).toHaveAttribute(
      "autocomplete",
      "username",
    );
    expect(input).toHaveAttribute("maxlength", "50");
    expect(input).toHaveAttribute("spellcheck", "false");
  });

  it("supports numeric input fields", () => {
    render(
      <Input type="number" min={0} step="0.01" />,
    );

    const input = screen.getByRole("spinbutton");

    expect(input).toHaveAttribute("min", "0");
    expect(input).toHaveAttribute("step", "0.01");
  });

  it("supports password input fields", () => {
    render(
      <Input label="Password" type="password" />,
    );

    expect(screen.getByLabelText("Password")).toHaveAttribute(
      "type",
      "password",
    );
  });

  it("removes error feedback when the error is cleared", () => {
    const { rerender } = render(
      <Input error="Invalid value." />,
    );

    expect(screen.getByRole("alert")).toBeInTheDocument();

    rerender(<Input />);

    expect(
      screen.queryByRole("alert"),
    ).not.toBeInTheDocument();

    expect(screen.getByRole("textbox")).not.toHaveAttribute(
      "aria-invalid",
    );
  });

  it("supports an accessible name without a visible label", () => {
    render(<Input aria-label="Search products" />);

    expect(
      screen.getByRole("textbox", {
        name: "Search products",
      }),
    ).toBeInTheDocument();
  });

  it("includes read-only values in native form data", () => {
    render(
      <form data-testid="form">
        <Input
          name="sku"
          value="VNA-001"
          readOnly
        />
      </form>,
    );

    const form = screen.getByTestId("form") as HTMLFormElement;
    const data = new FormData(form);

    expect(data.get("sku")).toBe("VNA-001");
  });

  it("excludes disabled values from native form data", () => {
    render(
      <form data-testid="form">
        <Input
          name="sku"
          defaultValue="VNA-001"
          disabled
        />
      </form>,
    );

    const form = screen.getByTestId("form") as HTMLFormElement;
    const data = new FormData(form);

    expect(data.has("sku")).toBe(false);
  });
});
