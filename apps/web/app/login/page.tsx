import { LoginForm } from "@/components/login-form";

export default function LoginPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-6xl flex-col justify-center gap-10 px-6 py-12 lg:flex-row lg:items-center">
      <section className="max-w-xl">
        <div className="mb-6 inline-flex rounded-full border border-border bg-white/50 px-4 py-2 text-sm text-muted">
          Invite-only migration workspace
        </div>
        <h1 className="font-[var(--font-heading)] text-5xl leading-tight text-foreground sm:text-6xl">
          Bring trusted course content into a calmer operating system.
        </h1>
        <p className="mt-6 max-w-lg text-lg leading-8 text-muted">
          CourseMigrate helps approved teams manage educational sources, review sync plans, and prepare
          publishing workflows without unsafe automation shortcuts.
        </p>
        <div className="mt-8 grid gap-4 sm:grid-cols-2">
          <div className="panel-surface rounded-panel p-5 shadow-glow">
            <p className="text-sm uppercase tracking-[0.2em] text-muted">Security</p>
            <p className="mt-2 text-base text-foreground">Whitelist-only access, isolated workspaces, auditable actions.</p>
          </div>
          <div className="panel-surface rounded-panel p-5 shadow-glow">
            <p className="text-sm uppercase tracking-[0.2em] text-muted">Phase 1</p>
            <p className="mt-2 text-base text-foreground">Login, dashboard, project wizard, and safe ingestion setup.</p>
          </div>
        </div>
      </section>
      <section className="w-full max-w-md">
        <LoginForm />
      </section>
    </main>
  );
}
