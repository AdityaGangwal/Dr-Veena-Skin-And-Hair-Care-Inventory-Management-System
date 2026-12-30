
import { describe, expect, it } from "vitest";

import { cn } from "@/lib/utils/cn";

describe("cn utility", () => {
  it("combines multiple class names", () => {
    expect(cn("flex", "items-center")).toBe(
      "flex items-center",
    );
  });

  it("handles conditional classes", () => {
    expect(
      cn("flex", {
        hidden: false,
        "items-center": true,
      }),
    ).toBe("flex items-center");
  });

  it("ignores empty and false values", () => {
    expect(
      cn("flex", false, null, undefined, ""),
    ).toBe("flex");
  });

  it("resolves conflicting padding classes", () => {
    expect(cn("px-4", "px-8")).toBe("px-8");
  });

  it("resolves conflicting background classes", () => {
    expect(
      cn("bg-red-500", "bg-green-500"),
    ).toBe("bg-green-500");
  });

  it("preserves non-conflicting classes", () => {
    expect(cn("px-4", "py-2", "flex")).toBe(
      "px-4 py-2 flex",
    );
  });

  it("handles nested class arrays", () => {
    expect(
      cn(["flex", ["items-center", "gap-2"]]),
    ).toBe("flex items-center gap-2");
  });

  it("preserves responsive variants", () => {
    expect(
      cn("px-4", "md:px-8"),
    ).toBe("px-4 md:px-8");
  });

  it("resolves conflicting responsive variants", () => {
    expect(
      cn("md:px-4", "md:px-8"),
    ).toBe("md:px-8");
  });

  it("returns an empty string without inputs", () => {
    expect(cn()).toBe("");
  });
  
    it("preserves text size and custom text colour", () => {
  expect(
    cn("text-sm", "text-text-primary"),
  ).toBe("text-sm text-text-primary");
});

it("preserves custom font family and font weight", () => {
  expect(
    cn("font-brand", "font-medium"),
  ).toBe("font-brand font-medium");
});

it("resolves custom background colour conflicts", () => {
  expect(
    cn("bg-primary", "bg-muted"),
  ).toBe("bg-muted");
});

it("resolves custom border colour conflicts", () => {
  expect(
    cn("border-input-border", "border-error"),
  ).toBe("border-error");
});

it("resolves custom border radius conflicts", () => {
  expect(
    cn("rounded-ui-md", "rounded-ui-lg"),
  ).toBe("rounded-ui-lg");
});

it("resolves custom shadow conflicts", () => {
  expect(
    cn("shadow-ui-sm", "shadow-ui-lg"),
  ).toBe("shadow-ui-lg");

});

it("allows standard radius to override custom radius", () => {
  expect(
    cn("rounded-ui-md", "rounded-full"),
  ).toBe("rounded-full");
});

it("allows custom radius to override standard radius", () => {
  expect(
    cn("rounded-lg", "rounded-ui-md"),
  ).toBe("rounded-ui-md");
});

it("resolves responsive custom radius conflicts", () => {
  expect(
    cn("md:rounded-ui-sm", "md:rounded-ui-xl"),
  ).toBe("md:rounded-ui-xl");
});

it("preserves radius classes at different breakpoints", () => {
  expect(
    cn("rounded-ui-sm", "md:rounded-ui-lg"),
  ).toBe("rounded-ui-sm md:rounded-ui-lg");
});

it("preserves radius and unrelated border utilities", () => {
  expect(
    cn(
      "rounded-ui-md",
      "border",
      "border-input-border",
    ),
  ).toBe(
    "rounded-ui-md border border-input-border",
  );
});


});