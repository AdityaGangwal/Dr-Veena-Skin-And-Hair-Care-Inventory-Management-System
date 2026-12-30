
import type { Metadata } from "next";

import { LoginForm } from "@/components/auth/login-form";

export const metadata: Metadata = {
  title: "Sign in | Veena Business OS",
  description:
    "Secure access to the Veena Business OS workspace.",
};

export default function LoginPage() {
  return (
    <section aria-labelledby="login-heading">
      <h1
        id="login-heading"
        className="
          brand-heading text-4xl
          text-primary sm:text-5xl
        "
      >
        Welcome back.
      </h1>

      <p
        className="
          mt-3 text-sm leading-relaxed
          text-text-secondary
        "
      >
        Your business is ready when you are.
      </p>

      <div className="mt-10">
        <LoginForm />
      </div>
    </section>
  );
}
