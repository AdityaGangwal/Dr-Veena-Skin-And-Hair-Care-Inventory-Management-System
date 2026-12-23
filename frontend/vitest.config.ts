import { defineConfig } from "vitest/config";
import { fileURLToPath } from "node:url";

export default defineConfig({
  resolve: {
    alias: {
      "@": fileURLToPath(
        new URL("./src", import.meta.url),
      ),
    },
  },

  test: {
    environment: "jsdom",

    environmentOptions: {
      jsdom: {
        url: "http://localhost:3000",
      },
    },

    globals: false,

    include: [
      "tests/**/*.test.ts",
      "tests/**/*.test.tsx",
    ],

    clearMocks: true,
    restoreMocks: true,
    unstubGlobals: true,

    coverage: {
      provider: "v8",

      reporter: [
        "text",
        "html",
        "json-summary",
      ],

      reportsDirectory: "./coverage",

      include: [
        "src/lib/api/**/*.ts",
      ],

      exclude: [
        "**/*.test.ts",
        "**/*.test.tsx",
        "**/*.d.ts",
      ],
        thresholds: {
        statements: 95,
        branches: 95,
        functions: 95,
        lines: 95,
        },
    },
  },
});


