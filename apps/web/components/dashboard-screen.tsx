"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";

import type { DashboardSummary, Workspace } from "@coursemigrate/types";

import { apiRequest } from "@/lib/api";
import { clearToken, getToken } from "@/lib/auth";
import { StatusPill } from "@/components/status-pill";

export function DashboardScreen() {
  const [selectedWorkspaceId, setSelectedWorkspaceId] = useState<string | null>(null);
  const token = typeof window === "undefined" ? null : getToken();

  const workspacesQuery = useQuery({
    queryKey: ["workspaces"],
    queryFn: () => apiRequest<Workspace[]>("/workspaces"),
    enabled: Boolean(token),
  });

  const activeWorkspaceId = (() => {
    if (selectedWorkspaceId) {
      return selectedWorkspaceId;
    }
    return workspacesQuery.data?.[0]?.id ?? null;
  })();

  const summaryQuery = useQuery({
    queryKey: ["workspace-summary", activeWorkspaceId],
    queryFn: () => apiRequest<DashboardSummary>(`/workspaces/${activeWorkspaceId}/summary`),
    enabled: Boolean(activeWorkspaceId),
  });

  if (!token) {
    return (
      <main className="mx-auto flex min-h-screen max-w-4xl items-center px-6 py-10">
        <section className="panel-surface w-full rounded-panel p-8 shadow-glow">
          <h1 className="font-[var(--font-heading)] text-4xl text-foreground">You are not signed in.</h1>
          <p className="mt-4 text-muted">Head back to the login page to continue into the invite-only workspace.</p>
          <Link className="mt-6 inline-flex rounded-2xl bg-accent px-5 py-3 text-white" href="/login">
            Return to login
          </Link>
        </section>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-7xl px-6 py-8">
      <header className="mb-8 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-muted">Dashboard</p>
          <h1 className="mt-3 font-[var(--font-heading)] text-5xl text-foreground">CourseMigrate control room</h1>
          <p className="mt-4 max-w-2xl text-base leading-7 text-muted">
            Review isolated workspaces, create a new migration project, and keep every sensitive action grounded in
            explicit authorization.
          </p>
        </div>
        <div className="flex gap-3">
          <Link className="rounded-2xl border border-border px-4 py-3 text-sm text-foreground" href="/projects/new">
            New project
          </Link>
          <button
            className="rounded-2xl bg-accent px-4 py-3 text-sm text-white"
            onClick={() => {
              clearToken();
              window.location.href = "/login";
            }}
            type="button"
          >
            Sign out
          </button>
        </div>
      </header>

      <section className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="grid gap-5">
          <div className="panel-surface rounded-panel p-6 shadow-glow">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-medium text-foreground">Workspaces</h2>
              <StatusPill tone="cool">{workspacesQuery.data?.length ?? 0} linked</StatusPill>
            </div>
            <div className="mt-5 grid gap-4">
              {workspacesQuery.data?.map((workspace) => (
                <button
                  key={workspace.id}
                  className={`rounded-3xl border px-5 py-4 text-left transition ${
                    activeWorkspaceId === workspace.id
                      ? "border-accent bg-white/90 shadow-glow"
                      : "border-border bg-white/60 hover:border-accent"
                  }`}
                  onClick={() => setSelectedWorkspaceId(workspace.id)}
                  type="button"
                >
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <p className="text-lg font-medium text-foreground">{workspace.name}</p>
                      <p className="text-sm text-muted">{workspace.slug}</p>
                    </div>
                    <StatusPill tone={workspace.membership.role === "workspace_admin" ? "success" : "neutral"}>
                      {workspace.membership.role}
                    </StatusPill>
                  </div>
                  {workspace.description ? <p className="mt-3 text-sm leading-6 text-muted">{workspace.description}</p> : null}
                </button>
              ))}
              {workspacesQuery.isLoading ? <p className="text-sm text-muted">Loading workspaces...</p> : null}
              {workspacesQuery.data?.length === 0 ? (
                <p className="text-sm leading-6 text-muted">No workspace yet. Seed demo data or create one through the API.</p>
              ) : null}
            </div>
          </div>
        </div>

        <aside className="panel-surface rounded-panel p-6 shadow-glow">
          <h2 className="text-xl font-medium text-foreground">Active workspace pulse</h2>
          {summaryQuery.isLoading ? <p className="mt-4 text-sm text-muted">Loading summary...</p> : null}
          {summaryQuery.data ? (
            <div className="mt-5 grid gap-4">
              <MetricCard label="Projects" value={summaryQuery.data.project_count} tone="neutral" />
              <MetricCard label="Draft projects" value={summaryQuery.data.pending_projects} tone="warm" />
              <MetricCard label="Active schedules" value={summaryQuery.data.active_schedules} tone="cool" />
              <MetricCard label="Sync runs" value={summaryQuery.data.last_sync_count} tone="success" />
            </div>
          ) : null}
          <div className="mt-6 rounded-3xl bg-[#123b34] p-5 text-white">
            <p className="text-sm uppercase tracking-[0.2em] text-white/70">Next action</p>
            <p className="mt-2 text-lg">Build your first compliant ingestion project with the guided wizard.</p>
            <Link className="mt-4 inline-flex rounded-2xl bg-white px-4 py-3 text-sm text-[#123b34]" href="/projects/new">
              Open the wizard
            </Link>
          </div>
        </aside>
      </section>
    </main>
  );
}

function MetricCard({
  label,
  value,
  tone,
}: {
  label: string;
  value: number;
  tone: "neutral" | "warm" | "cool" | "success";
}) {
  return (
    <div className="rounded-3xl border border-border bg-white/70 p-4">
      <div className="flex items-center justify-between gap-4">
        <p className="text-sm text-muted">{label}</p>
        <StatusPill tone={tone}>{label}</StatusPill>
      </div>
      <p className="mt-3 text-4xl font-semibold text-foreground">{value}</p>
    </div>
  );
}
