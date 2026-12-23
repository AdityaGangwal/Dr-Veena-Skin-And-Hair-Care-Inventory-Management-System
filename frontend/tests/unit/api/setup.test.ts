import {
  describe,
  it,
  expect,
  vi,
} from "vitest";

import {
  isRoleCode,
} from "@/lib/api/auth-validation";

describe("Frontend testing infrastructure", () => {
  it("executes basic assertions", () => {
    expect(2 + 2).toBe(4);
  });

  it("provides a browser environment", () => {
    expect(window).toBeDefined();
    expect(document).toBeDefined();
  });

  it("uses the expected frontend origin", () => {
    expect(window.location.origin).toBe(
      "http://localhost:3000",
    );
  });

  it("resolves application path aliases", () => {
    expect(isRoleCode("OWNER")).toBe(true);
    expect(isRoleCode("INVALID")).toBe(false);
  });

  it("supports function mocking", () => {
    const mockFunction = vi.fn();

    mockFunction("test");

    expect(mockFunction).toHaveBeenCalledTimes(1);
    expect(mockFunction).toHaveBeenCalledWith(
      "test",
    );
  });

  it("supports asynchronous mocking", async () => {
    const mockRequest = vi.fn()
      .mockResolvedValue({
        status: "healthy",
      });

    const response = await mockRequest();

    expect(response).toEqual({
      status: "healthy",
    });
  });
});