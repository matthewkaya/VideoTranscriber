export default function BlockedPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl items-center px-6 py-12">
      <section className="panel-surface w-full rounded-panel p-8 shadow-glow">
        <p className="text-sm uppercase tracking-[0.2em] text-muted">Access blocked</p>
        <h1 className="mt-4 font-[var(--font-heading)] text-4xl text-foreground">This email is not on the whitelist.</h1>
        <p className="mt-4 max-w-xl text-base leading-7 text-muted">
          CourseMigrate does not offer public signup. Ask an administrator to add your email address before
          trying again.
        </p>
      </section>
    </main>
  );
}
