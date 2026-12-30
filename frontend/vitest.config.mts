
import { defineConfig } from "vitest/config";
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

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

    setupFiles: ["./tests/setup.ts"],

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
        // API communication
        "src/lib/api/**/*.ts",

        // Authentication state management
        "src/contexts/auth-context.ts",
        "src/contexts/auth-provider.tsx",

        // Authentication hooks
        "src/hooks/use-auth.ts",

        // Shared utilities
        "src/lib/utils/**/*.ts",

        // Reusable UI components
        "src/components/ui/**/*.tsx",

        // Input validation
        "src/lib/validation/**/*.ts",

        // Authentication interfaces
        "src/components/auth/login-form.tsx",
        "src/components/auth/auth-guard.tsx",

        // Protected workspace
        "src/components/dashboard/dashboard-view.tsx",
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
