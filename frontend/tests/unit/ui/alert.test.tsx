
import { createRef, useState } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { Alert } from "@/components/ui/alert";

describe("Alert", () => {
  // 1
  it("renders its message", () => {
    render(<Alert>System information.</Alert>);

    expect(
      screen.getByText("System information."),
    ).toBeInTheDocument();
  });

  // 2
  it("defaults to the info variant", () => {
    const { container } = render(
      <Alert>Information</Alert>,
    );

    expect(container.firstElementChild).toHaveClass(
      "bg-info-soft",
      "text-info",
    );
  });

  // 3
  it("renders the success variant", () => {
    const { container } = render(
      <Alert variant="success">Saved</Alert>,
    );

    expect(container.firstElementChild).toHaveClass(
      "bg-success-soft",
      "text-success",
    );
  });

  // 4
  it("renders the warning variant", () => {
    const { container } = render(
      <Alert variant="warning">Low stock</Alert>,
    );

    expect(container.firstElementChild).toHaveClass(
      "bg-warning-soft",
      "text-warning",
    );
  });

  // 5
  it("renders the error variant", () => {
    const { container } = render(
      <Alert variant="error">Failed</Alert>,
    );

    expect(container.firstElementChild).toHaveClass(
      "bg-error-soft",
      "text-error",
    );
  });

  // 6
  it("renders the explicit info variant", () => {
    const { container } = render(
      <Alert variant="info">Information</Alert>,
    );

    expect(container.firstElementChild).toHaveClass(
      "bg-info-soft",
      "text-info",
    );
  });

  // 7
  it("uses an assertive alert role for errors", () => {
    render(
      <Alert variant="error">Authentication failed</Alert>,
    );

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Authentication failed",
    );
  });

  // 8
  it("uses a status role for success messages", () => {
    render(
      <Alert variant="success">Saved successfully</Alert>,
    );

    expect(screen.getByRole("status")).toHaveTextContent(
      "Saved successfully",
    );
  });

  // 9
  it("uses a status role for warning messages", () => {
    render(
      <Alert variant="warning">Low stock</Alert>,
    );

    expect(screen.getByRole("status")).toHaveTextContent(
      "Low stock",
    );
  });

  // 10
  it("uses a status role for information", () => {
    render(
      <Alert variant="info">Information</Alert>,
    );

    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  // 11
  it("supports overriding the announcement role", () => {
    render(
      <Alert variant="warning" role="alert">
        Urgent warning
      </Alert>,
    );

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Urgent warning",
    );
  });

  // 12
  it("renders an optional title", () => {
    render(
      <Alert title="Connection error">
        Try again later.
      </Alert>,
    );

    expect(
      screen.getByText("Connection error"),
    ).toBeInTheDocument();

    expect(
      screen.getByText("Try again later."),
    ).toBeInTheDocument();
  });

  // 13
  it("supports alerts without a title", () => {
    render(<Alert>Information</Alert>);

    expect(screen.getByRole("status")).toHaveTextContent(
      "Information",
    );

    expect(
      screen.getByRole("status").querySelector("p"),
    ).toBeNull();
  });

  // 14
  it("supports React elements as message content", () => {
    render(
      <Alert>
        <strong>Important:</strong> Check your connection.
      </Alert>,
    );

    expect(
      screen.getByText("Important:"),
    ).toBeInTheDocument();
  });

  // 15
  it("renders an icon by default", () => {
    const { container } = render(
      <Alert>Information</Alert>,
    );

    expect(
      container.querySelector("svg"),
    ).toBeInTheDocument();
  });

  // 16
  it("hides the icon from assistive technology", () => {
    const { container } = render(
      <Alert>Information</Alert>,
    );

    const icon = container.querySelector("svg");

    expect(icon).toHaveAttribute("aria-hidden", "true");
    expect(icon).toHaveAttribute("focusable", "false");
  });

  // 17
  it("supports hiding the variant icon", () => {
    const { container } = render(
      <Alert showIcon={false}>Information</Alert>,
    );

    expect(container.querySelector("svg")).toBeNull();
  });

  // 18
  it("does not render a dismiss button by default", () => {
    render(<Alert>Information</Alert>);

    expect(
      screen.queryByRole("button"),
    ).not.toBeInTheDocument();
  });

  // 19
  it("renders an accessible dismiss button", () => {
    render(
      <Alert onDismiss={vi.fn()}>
        Information
      </Alert>,
    );

    expect(
      screen.getByRole("button", {
        name: "Dismiss notification",
      }),
    ).toBeInTheDocument();
  });

  // 20
  it("supports a custom dismiss label", () => {
    render(
      <Alert
        onDismiss={vi.fn()}
        dismissLabel="Dismiss login error"
      >
        Invalid credentials
      </Alert>,
    );

    expect(
      screen.getByRole("button", {
        name: "Dismiss login error",
      }),
    ).toBeInTheDocument();
  });

  // 21
  it("calls the dismissal callback", async () => {
    const user = userEvent.setup();
    const onDismiss = vi.fn();

    render(
      <Alert onDismiss={onDismiss}>
        Information
      </Alert>,
    );

    await user.click(screen.getByRole("button"));

    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  // 22
  it("leaves dismissal controlled by the parent", async () => {
    const user = userEvent.setup();

    render(
      <Alert onDismiss={vi.fn()}>
        Information
      </Alert>,
    );

    await user.click(screen.getByRole("button"));

    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  // 23
  it("supports parent-controlled removal", async () => {
    const user = userEvent.setup();

    function DismissibleAlert() {
      const [visible, setVisible] = useState(true);

      return visible ? (
        <Alert onDismiss={() => setVisible(false)}>
          Information
        </Alert>
      ) : null;
    }

    render(<DismissibleAlert />);

    await user.click(screen.getByRole("button"));

    expect(
      screen.queryByRole("status"),
    ).not.toBeInTheDocument();
  });

  // 24
  it("does not submit a surrounding form", async () => {
    const user = userEvent.setup();

    const onSubmit = vi.fn(
      (event: React.FormEvent) => {
        event.preventDefault();
      },
    );

    render(
      <form onSubmit={onSubmit}>
        <Alert onDismiss={vi.fn()}>
          Information
        </Alert>
      </form>,
    );

    await user.click(screen.getByRole("button"));

    expect(onSubmit).not.toHaveBeenCalled();
  });

  // 25
  it("supports keyboard dismissal", async () => {
    const user = userEvent.setup();
    const onDismiss = vi.fn();

    render(
      <Alert onDismiss={onDismiss}>
        Information
      </Alert>,
    );

    await user.tab();

    expect(screen.getByRole("button")).toHaveFocus();

    await user.keyboard("{Enter}");

    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  // 26
  it("keeps the dismiss button outside the live region", () => {
    render(
      <Alert variant="error" onDismiss={vi.fn()}>
        Authentication failed
      </Alert>,
    );

    expect(
      screen.getByRole("alert"),
    ).not.toContainElement(screen.getByRole("button"));
  });

  // 27
  it("supports custom CSS classes", () => {
    const { container } = render(
      <Alert className="mt-4">
        Information
      </Alert>,
    );

    expect(container.firstElementChild).toHaveClass(
      "mt-4",
    );
  });

  // 28
  it("supports React 19 refs", () => {
    const ref = createRef<HTMLDivElement>();

    const { container } = render(
      <Alert ref={ref}>Information</Alert>,
    );

    expect(ref.current).toBe(
      container.firstElementChild,
    );
  });

  // 29
  it("forwards native container attributes", () => {
    render(
      <Alert
        id="login-error"
        data-testid="notification"
      >
        Information
      </Alert>,
    );

    expect(
      screen.getByTestId("notification"),
    ).toHaveAttribute("id", "login-error");
  });

  // 30
  it("updates its variant and role when props change", () => {
    const { rerender, container } = render(
      <Alert variant="info">Connecting</Alert>,
    );

    expect(screen.getByRole("status")).toBeInTheDocument();

    rerender(
      <Alert variant="error">Connection failed</Alert>,
    );

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Connection failed",
    );

    expect(
      screen.queryByRole("status"),
    ).not.toBeInTheDocument();

    expect(container.firstElementChild).toHaveClass(
      "bg-error-soft",
    );

    expect(container.firstElementChild).not.toHaveClass(
      "bg-info-soft",
    );
  });
});
