
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import {
  Spinner,
  type SpinnerSize,
} from "@/components/ui/spinner";

describe("Spinner", () => {
  it("renders an accessible loading status", () => {
    render(<Spinner />);

    expect(screen.getByRole("status")).toBeInTheDocument();
    expect(screen.getByText("Loading")).toBeInTheDocument();
  });

  it("uses medium size by default", () => {
    render(<Spinner />);

    const icon = screen
      .getByRole("status")
      .querySelector("svg");

    expect(icon).toHaveClass("size-5");
  });

  it.each<[SpinnerSize, string]>([
    ["sm", "size-4"],
    ["md", "size-5"],
    ["lg", "size-8"],
    ["xl", "size-12"],
  ])("renders the %s size correctly", (size, expected) => {
    render(<Spinner size={size} />);

    const icon = screen
      .getByRole("status")
      .querySelector("svg");

    expect(icon).toHaveClass(expected);
  });

  it("supports a custom loading label", () => {
    render(<Spinner label="Loading inventory" />);

    expect(
      screen.getByText("Loading inventory"),
    ).toBeInTheDocument();
  });

  it("supports custom CSS classes", () => {
    render(
      <Spinner className="text-primary opacity-75" />,
    );

    expect(screen.getByRole("status")).toHaveClass(
      "text-primary",
      "opacity-75",
    );
  });

  it("applies the rotation animation", () => {
    render(<Spinner />);

    const icon = screen
      .getByRole("status")
      .querySelector("svg");

    expect(icon).toHaveClass("animate-spin");
  });

  it("supports reduced-motion preferences", () => {
    render(<Spinner />);

    const icon = screen
      .getByRole("status")
      .querySelector("svg");

    expect(icon).toHaveClass(
      "motion-reduce:animate-none",
    );
  });

  it("hides the SVG from assistive technology", () => {
    render(<Spinner />);

    const icon = screen
      .getByRole("status")
      .querySelector("svg");

    expect(icon).toHaveAttribute("aria-hidden", "true");
    expect(icon).toHaveAttribute("focusable", "false");
  });

  it("supports decorative mode", () => {
    const { container } = render(
      <Spinner decorative />,
    );

    expect(
      screen.queryByRole("status"),
    ).not.toBeInTheDocument();

    expect(
      screen.queryByText("Loading"),
    ).not.toBeInTheDocument();

    expect(container.firstElementChild).toHaveAttribute(
      "aria-hidden",
      "true",
    );
  });

  it("keeps accessible text visually hidden", () => {
    render(<Spinner />);

    expect(screen.getByText("Loading")).toHaveClass(
      "sr-only",
    );
  });

  it("does not render a focusable control", () => {
    render(<Spinner />);

    expect(screen.getByRole("status")).not.toHaveAttribute(
      "tabindex",
    );

    expect(
      screen.queryByRole("button"),
    ).not.toBeInTheDocument();
  });
});
