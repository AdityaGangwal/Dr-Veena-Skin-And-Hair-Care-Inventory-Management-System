
import { useState } from "react";

import {
  render,
  renderHook,
  screen,
  act,
} from "@testing-library/react";

import userEvent from "@testing-library/user-event";

import {
  describe,
  it,
  expect,
} from "vitest";

// --------------------------------------------------
// Synthetic test component
// --------------------------------------------------

function Counter() {
  const [count, setCount] = useState(0);

  return (
    <div>
      <p>Count: {count}</p>

      <button
        onClick={() =>
          setCount((previous) => previous + 1)
        }
      >
        Increment
      </button>
    </div>
  );
}

// --------------------------------------------------
// React testing infrastructure
// --------------------------------------------------

describe("React testing infrastructure", () => {
  it("renders a React component", () => {
    render(<Counter />);

    expect(
      screen.getByText("Count: 0"),
    ).toBeInTheDocument();
  });

  it("finds an accessible button", () => {
    render(<Counter />);

    expect(
      screen.getByRole("button", {
        name: "Increment",
      }),
    ).toBeEnabled();
  });

  it("handles realistic user interactions", async () => {
    const user = userEvent.setup();

    render(<Counter />);

    await user.click(
      screen.getByRole("button", {
        name: "Increment",
      }),
    );

    expect(
      screen.getByText("Count: 1"),
    ).toBeInTheDocument();
  });

  it("supports consecutive state updates", async () => {
    const user = userEvent.setup();

    render(<Counter />);

    const button = screen.getByRole("button", {
      name: "Increment",
    });

    await user.click(button);
    await user.click(button);

    expect(
      screen.getByText("Count: 2"),
    ).toBeInTheDocument();
  });

  it("supports React hook testing", () => {
    const { result } = renderHook(() =>
      useState(0),
    );

    expect(result.current[0]).toBe(0);

    act(() => {
      result.current[1](5);
    });

    expect(result.current[0]).toBe(5);
  });

  it("supports component unmounting", () => {
    const { unmount } = render(<Counter />);

    expect(
      screen.getByText("Count: 0"),
    ).toBeInTheDocument();

    unmount();

    expect(
      screen.queryByText("Count: 0"),
    ).not.toBeInTheDocument();
  });

  it("supports disabled element assertions", () => {
    render(
      <button disabled>
        Submit
      </button>,
    );

    expect(
      screen.getByRole("button", {
        name: "Submit",
      }),
    ).toBeDisabled();
  });

  it("supports asynchronous DOM queries", async () => {
    render(<Counter />);

    const element =
      await screen.findByText("Count: 0");

    expect(element).toBeVisible();
  });
});
