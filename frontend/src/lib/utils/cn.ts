
import { clsx, type ClassValue } from "clsx";
import { extendTailwindMerge } from "tailwind-merge";

/**
 * Tailwind class merger configured with
 * Veena Business OS design tokens.
 */
const customTwMerge = extendTailwindMerge({
  extend: {
    theme: {
      radius: [
        "ui-sm",
        "ui-md",
        "ui-lg",
        "ui-xl",
      ],
    },
  },
});

/**
 * Combines conditional CSS classes and resolves
 * conflicting Tailwind utility classes.
 */
export function cn(...inputs: ClassValue[]) {
  return customTwMerge(clsx(inputs));
}
