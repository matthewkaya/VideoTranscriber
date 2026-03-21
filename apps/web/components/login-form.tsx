"use client";

import { useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { startTransition, useState } from "react";

import { saveToken } from "@/lib/auth";
import { apiRequest } from "@/lib/api";
import { loginSchema } from "@/lib/validation";

type FormState = {
  email: string;
  password: string;
};

export function LoginForm() {
  const router = useRouter();
  const [formState, setFormState] = useState<FormState>({
    email: "admin@example.com",
    password: "ChangeMe123!",
  });
  const [error, setError] = useState<string | null>(null);

  const loginMutation = useMutation({
    mutationFn: async () => {
      const parsed = loginSchema.parse(formState);
      return apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify(parsed),
      });
    },
    onSuccess: (data) => {
      saveToken(data.access_token);
      startTransition(() => {
        router.push("/dashboard");
      });
    },
    onError: (mutationError: Error) => {
      if (mutationError.message.includes("not whitelisted")) {
        router.push("/blocked");
        return;
      }
      setError(mutationError.message);
    },
  });

  return (
    <div className="panel-surface rounded-panel p-8 shadow-glow">
      <p className="text-sm uppercase tracking-[0.2em] text-muted">Sign in</p>
      <h2 className="mt-4 font-[var(--font-heading)] text-3xl text-foreground">Continue into your workspace</h2>
      <p className="mt-3 text-sm leading-6 text-muted">
        Demo credentials are prefilled for the seeded development environment.
      </p>
      <form
        className="mt-8 grid gap-4"
        onSubmit={(event) => {
          event.preventDefault();
          setError(null);
          loginMutation.mutate();
        }}
      >
        <label className="grid gap-2 text-sm text-foreground">
          Email
          <input
            className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none transition focus:border-accent"
            value={formState.email}
            onChange={(event) => setFormState((current) => ({ ...current, email: event.target.value }))}
            type="email"
            placeholder="you@example.com"
          />
        </label>
        <label className="grid gap-2 text-sm text-foreground">
          Password
          <input
            className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none transition focus:border-accent"
            value={formState.password}
            onChange={(event) => setFormState((current) => ({ ...current, password: event.target.value }))}
            type="password"
            placeholder="Your password"
          />
        </label>
        {error ? <p className="text-sm text-red-700">{error}</p> : null}
        <button
          className="mt-2 rounded-2xl bg-accent px-5 py-3 text-sm font-medium text-white transition hover:bg-[#0f433a] disabled:opacity-60"
          disabled={loginMutation.isPending}
          type="submit"
        >
          {loginMutation.isPending ? "Signing in..." : "Sign in"}
        </button>
      </form>
    </div>
  );
}
