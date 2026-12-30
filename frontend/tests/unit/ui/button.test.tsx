
import { createRef } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import {
  Button,
  type ButtonVariant,
  type ButtonSize,
} from "@/components/ui/button";

describe("Button", () => {
  it("renders its children", () => {
    render(<Button>Save changes</Button>);

    expect(
      screen.getByRole("button", {
        name: "Save changes",
      }),
    ).toBeInTheDocument();
  });

  it("defaults to type button", () => {
    render(<Button>Save</Button>);

    expect(screen.getByRole("button")).toHaveAttribute(
      "type",
      "button",
    );
  });

  it("uses the primary variant by default", () => {
    render(<Button>Save</Button>);

    expect(screen.getByRole("button")).toHaveClass(
      "bg-primary",
      "text-on-brand",
    );
  });

  it("uses medium size by default", () => {
    render(<Button>Save</Button>);

    expect(screen.getByRole("button")).toHaveClass(
      "min-h-11",
    );
  });

  it.each<[ButtonVariant, string]>([
    ["primary", "bg-primary"],
    ["secondary", "bg-muted"],
    ["outline", "border-input-border"],
    ["destructive", "bg-error"],
    ["ghost", "bg-transparent"],
  ])("renders the %s variant", (variant, expected) => {
    render(<Button variant={variant}>Action</Button>);

    expect(screen.getByRole("button")).toHaveClass(
      expected,
    );
  });

  it.each<[ButtonSize, string]>([
    ["sm", "min-h-9"],
    ["md", "min-h-11"],
    ["lg", "min-h-12"],
    ["icon", "size-11"],
  ])("renders the %s size", (size, expected) => {
    render(<Button size={size}>Action</Button>);

    expect(screen.getByRole("button")).toHaveClass(
      expected,
    );
  });

  it("supports full-width buttons", () => {
    render(<Button fullWidth>Save</Button>);

    expect(screen.getByRole("button")).toHaveClass(
      "w-full",
    );
  });

  it("supports custom classes", () => {
    render(
      <Button className="mt-4">Save</Button>,
    );

    expect(screen.getByRole("button")).toHaveClass(
      "mt-4",
    );
  });

  it("resolves conflicting Tailwind classes", () => {
    render(
      <Button className="px-8">Save</Button>,
    );

    const button = screen.getByRole("button");

    expect(button).toHaveClass("px-8");
    expect(button).not.toHaveClass("px-4");
  });

  it("calls the click handler", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();

    render(
      <Button onClick={onClick}>Save</Button>,
    );

    await user.click(screen.getByRole("button"));

    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("supports the disabled state", () => {
    render(<Button disabled>Save</Button>);

    expect(screen.getByRole("button")).toBeDisabled();
  });

  it("does not call the handler when disabled", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();

    render(
      <Button disabled onClick={onClick}>
        Save
      </Button>,
    );

    await user.click(screen.getByRole("button"));

    expect(onClick).not.toHaveBeenCalled();
  });

  it("disables the button while loading", () => {
    render(<Button loading>Save</Button>);

    expect(screen.getByRole("button")).toBeDisabled();
  });

  it("sets aria-busy while loading", () => {
    render(<Button loading>Save</Button>);

    expect(screen.getByRole("button")).toHaveAttribute(
      "aria-busy",
      "true",
    );
  });

  it("does not set aria-busy when idle", () => {
    render(<Button>Save</Button>);

    expect(screen.getByRole("button")).not.toHaveAttribute(
      "aria-busy",
    );
  });

  it("renders custom loading text", () => {
    render(
      <Button loading loadingText="Saving...">
        Save
      </Button>,
    );

    expect(
      screen.getByRole("button", {
        name: "Saving...",
      }),
    ).toBeInTheDocument();
  });

  it("preserves children without loading text", () => {
    render(<Button loading>Save</Button>);

    expect(
      screen.getByRole("button", { name: "Save" }),
    ).toBeInTheDocument();
  });

  it("renders a decorative spinner while loading", () => {
    render(<Button loading>Save</Button>);

    const icon = screen
      .getByRole("button")
      .querySelector("svg");

    expect(icon).toHaveClass("animate-spin");
    expect(icon).toHaveAttribute("aria-hidden", "true");

    expect(
      screen.queryByRole("status"),
    ).not.toBeInTheDocument();
  });

  it("uses a small spinner for small buttons", () => {
    render(
      <Button loading size="sm">Save</Button>,
    );

    const icon = screen
      .getByRole("button")
      .querySelector("svg");

    expect(icon).toHaveClass("size-4");
  });

  it("does not call the handler while loading", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();

    render(
      <Button loading onClick={onClick}>
        Save
      </Button>,
    );

    await user.click(screen.getByRole("button"));

    expect(onClick).not.toHaveBeenCalled();
  });

  it("renders a leading icon", () => {
    render(
      <Button
        leftIcon={<svg data-testid="left-icon" />}
      >
        Save
      </Button>,
    );

    expect(
      screen.getByTestId("left-icon"),
    ).toBeInTheDocument();
  });

  it("renders a trailing icon", () => {
    render(
      <Button
        rightIcon={<svg data-testid="right-icon" />}
      >
        Continue
      </Button>,
    );

    expect(
      screen.getByTestId("right-icon"),
    ).toBeInTheDocument();
  });

  it("hides leading and trailing icons while loading", () => {
    render(
      <Button
        loading
        leftIcon={<svg data-testid="left-icon" />}
        rightIcon={<svg data-testid="right-icon" />}
      >
        Save
      </Button>,
    );

    expect(
      screen.queryByTestId("left-icon"),
    ).not.toBeInTheDocument();

    expect(
      screen.queryByTestId("right-icon"),
    ).not.toBeInTheDocument();
  });

  it("hides decorative icons from assistive technology", () => {
    render(
      <Button
        leftIcon={<svg data-testid="left-icon" />}
      >
        Save
      </Button>,
    );

    expect(
      screen.getByTestId("left-icon").parentElement,
    ).toHaveAttribute("aria-hidden", "true");
  });

  it("supports an accessible icon-only button", () => {
    render(
      <Button
        size="icon"
        aria-label="Open settings"
      >
        <svg aria-hidden="true" />
      </Button>,
    );

    expect(
      screen.getByRole("button", {
        name: "Open settings",
      }),
    ).toBeInTheDocument();
  });

  it("does not submit a form by default", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn(
      (event: React.FormEvent) => {
        event.preventDefault();
      },
    );

    render(
      <form onSubmit={onSubmit}>
        <Button>Cancel</Button>
      </form>,
    );

    await user.click(screen.getByRole("button"));

    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("supports explicit form submission", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn(
      (event: React.FormEvent) => {
        event.preventDefault();
      },
    );

    render(
      <form onSubmit={onSubmit}>
        <Button type="submit">Submit</Button>
      </form>,
    );

    await user.click(screen.getByRole("button"));

    expect(onSubmit).toHaveBeenCalledTimes(1);
  });

  it("supports reset buttons", () => {
    render(
      <Button type="reset">Reset</Button>,
    );

    expect(screen.getByRole("button")).toHaveAttribute(
      "type",
      "reset",
    );
  });

  it("supports keyboard focus and activation", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();

    render(
      <Button onClick={onClick}>Save</Button>,
    );

    await user.tab();

    expect(screen.getByRole("button")).toHaveFocus();

    await user.keyboard("{Enter}");

    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("skips disabled buttons during keyboard navigation", async () => {
    const user = userEvent.setup();

    render(
      <>
        <Button disabled>Disabled</Button>
        <Button>Available</Button>
      </>,
    );

    await user.tab();

    expect(
      screen.getByRole("button", {
        name: "Available",
      }),
    ).toHaveFocus();
  });

  it("supports React 19 refs", () => {
    const ref = createRef<HTMLButtonElement>();

    render(<Button ref={ref}>Save</Button>);

    expect(ref.current).toBe(
      screen.getByRole("button"),
    );
  });

  it("forwards native HTML attributes", () => {
    render(
      <Button
        id="save-button"
        name="action"
        value="save"
        title="Save changes"
      >
        Save
      </Button>,
    );

    const button = screen.getByRole("button");

    expect(button).toHaveAttribute("id", "save-button");
    expect(button).toHaveAttribute("name", "action");
    expect(button).toHaveAttribute("value", "save");
    expect(button).toHaveAttribute(
      "title",
      "Save changes",
    );
  });

  it("becomes interactive when loading completes", async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();

    const { rerender } = render(
      <Button loading onClick={onClick}>
        Save
      </Button>,
    );

    expect(screen.getByRole("button")).toBeDisabled();

    rerender(
      <Button loading={false} onClick={onClick}>
        Save
      </Button>,
    );

    expect(screen.getByRole("button")).toBeEnabled();

    await user.click(screen.getByRole("button"));

    expect(onClick).toHaveBeenCalledTimes(1);
  });
});
