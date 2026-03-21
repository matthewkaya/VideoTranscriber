"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import type { Workspace } from "@coursemigrate/types";

import { apiRequest } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { projectCreateSchema, wizardSchema } from "@/lib/validation";
import { StatusPill } from "@/components/status-pill";

const sourceChoices = [
  { value: "youtube", label: "YouTube", hint: "Official public metadata and captions when permitted." },
  { value: "circle", label: "Circle", hint: "Official API, export, or manual upload only." },
  { value: "skool", label: "Skool", hint: "Provider-approved export or link-only flow." },
];

const mediaChoices = [
  {
    value: "user_uploaded_transcription",
    label: "User-uploaded media + local transcription",
    hint: "Upload files you own or control, then transcribe locally.",
  },
  {
    value: "official_captions",
    label: "Official captions / transcript API",
    hint: "Fast path for sources with documented caption access.",
  },
  {
    value: "link_only",
    label: "Link-only metadata",
    hint: "Save lesson metadata and source URLs without downloading media.",
  },
];

export function ProjectWizardScreen() {
  const router = useRouter();
  const token = typeof window === "undefined" ? null : getToken();
  const [currentStep, setCurrentStep] = useState(1);
  const [error, setError] = useState<string | null>(null);
  const [formState, setFormState] = useState({
    workspace_id: "",
    name: "",
    slug: "",
    description: "",
    source_type: "youtube",
    source_url: "",
    access_mode: "official_api",
    media_strategy: "official_captions",
    google_enabled: false,
    drive_folder_strategy: "create_new",
    classroom_mode: "draft_review",
    ai_enabled: true,
    embedding_model: "text-embedding-3-small",
    chat_model: "gpt-4o-mini",
    citation_behavior: "required",
  });

  const workspacesQuery = useQuery({
    queryKey: ["wizard-workspaces"],
    queryFn: () => apiRequest<Workspace[]>("/workspaces"),
    enabled: Boolean(token),
  });
  const availableWorkspaces = workspacesQuery.data ?? [];

  useEffect(() => {
    if (availableWorkspaces.length === 0) {
      return;
    }

    const selectedWorkspaceExists = availableWorkspaces.some((workspace) => workspace.id === formState.workspace_id);
    if (selectedWorkspaceExists) {
      return;
    }

    setFormState((current) => ({ ...current, workspace_id: availableWorkspaces[0].id }));
  }, [availableWorkspaces, formState.workspace_id]);

  const projectPayloadCandidate = {
    workspace_id: formState.workspace_id,
    name: formState.name.trim(),
    slug: formState.slug.trim(),
    description: formState.description.trim() || undefined,
    source_type: formState.source_type,
  };
  const projectPayloadValidation = projectCreateSchema.safeParse(projectPayloadCandidate);

  const createProjectMutation = useMutation({
    mutationFn: async () => {
      const projectPayloadResult = projectCreateSchema.safeParse(projectPayloadCandidate);
      if (!projectPayloadResult.success) {
        throw new Error(getProjectValidationMessage(projectPayloadResult.error.issues[0], availableWorkspaces.length));
      }

      const wizardPayload = wizardSchema.parse({
        current_step: 4,
        source_payload: {
          source_url: formState.source_url,
          access_mode: formState.access_mode,
        },
        media_payload: {
          strategy: formState.media_strategy,
        },
        google_payload: {
          enabled: formState.google_enabled,
          drive_folder_strategy: formState.drive_folder_strategy,
          publish_mode: formState.classroom_mode,
        },
        ai_payload: {
          enabled: formState.ai_enabled,
          embedding_model: formState.embedding_model,
          chat_model: formState.chat_model,
          citation_behavior: formState.citation_behavior,
        },
        completed_steps: ["source", "media", "google", "ai"],
      });

      const project = await apiRequest<{ id: string; workspace_id: string }>("/projects", {
        method: "POST",
        body: JSON.stringify(projectPayloadResult.data),
      });
      await apiRequest(`/projects/${project.workspace_id}/${project.id}/wizard`, {
        method: "PUT",
        body: JSON.stringify(wizardPayload),
      });
      return project;
    },
    onSuccess: (project) => {
      router.push("/dashboard");
      window.alert(`Project ${project.id} created. Continue building sync and publishing flows from the dashboard.`);
    },
    onError: (mutationError: Error) => {
      setError(mutationError.message);
    },
  });
  const canCreateProject =
    !workspacesQuery.isLoading &&
    availableWorkspaces.length > 0 &&
    projectPayloadValidation.success &&
    !createProjectMutation.isPending;

  const progress = Math.round((currentStep / 4) * 100);

  if (!token) {
    return (
      <main className="mx-auto flex min-h-screen max-w-4xl items-center px-6 py-10">
        <section className="panel-surface w-full rounded-panel p-8 shadow-glow">
          <h1 className="font-[var(--font-heading)] text-4xl text-foreground">Sign in first</h1>
          <p className="mt-4 text-muted">The project wizard is available only after authentication.</p>
          <Link className="mt-6 inline-flex rounded-2xl bg-accent px-5 py-3 text-white" href="/login">
            Return to login
          </Link>
        </section>
      </main>
    );
  }

  return (
    <main className="mx-auto max-w-6xl px-6 py-8">
      <header className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-muted">New project wizard</p>
          <h1 className="mt-3 font-[var(--font-heading)] text-5xl text-foreground">Shape a safe migration plan</h1>
          <p className="mt-4 max-w-2xl text-base leading-7 text-muted">
            This 4-step flow stores source setup, media strategy, Google distribution intent, and AI tutor options
            without bypassing provider security requirements.
          </p>
        </div>
        <StatusPill tone="cool">{progress}% ready</StatusPill>
      </header>

      <div className="mt-8 h-3 w-full rounded-full bg-white/60">
        <div className="h-3 rounded-full bg-gradient-to-r from-accentWarm via-accent to-accentCool" style={{ width: `${progress}%` }} />
      </div>

      <section className="mt-8 grid gap-6 lg:grid-cols-[0.92fr_1.08fr]">
        <aside className="panel-surface rounded-panel p-6 shadow-glow">
          <h2 className="text-xl font-medium">Steps</h2>
          <div className="mt-5 grid gap-3">
            {[
              "1. Source definition",
              "2. Media & transcript strategy",
              "3. Google Classroom distribution",
              "4. AI tutor setup",
            ].map((stepLabel, index) => (
              <button
                key={stepLabel}
                className={`rounded-3xl border px-4 py-4 text-left transition ${
                  currentStep === index + 1 ? "border-accent bg-white/90" : "border-border bg-white/60"
                }`}
                onClick={() => setCurrentStep(index + 1)}
                type="button"
              >
                {stepLabel}
              </button>
            ))}
          </div>
          <div className="mt-6 rounded-3xl bg-[#123b34] p-5 text-white">
            <p className="text-sm uppercase tracking-[0.2em] text-white/70">Compliance note</p>
            <p className="mt-3 text-sm leading-6">
              If a source requires fresh login or MFA, the product must pause and request user action instead of trying
              to automate around it.
            </p>
          </div>
        </aside>

        <section className="panel-surface rounded-panel p-6 shadow-glow">
          <div className="grid gap-4">
            <label className="grid gap-2 text-sm text-foreground">
              Workspace
              <select
                className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                disabled={workspacesQuery.isLoading || availableWorkspaces.length === 0}
                value={formState.workspace_id}
                onChange={(event) => setFormState((current) => ({ ...current, workspace_id: event.target.value }))}
              >
                <option value="">
                  {workspacesQuery.isLoading ? "Loading workspaces..." : "Select workspace"}
                </option>
                {availableWorkspaces.map((workspace) => (
                  <option key={workspace.id} value={workspace.id}>
                    {workspace.name}
                  </option>
                ))}
              </select>
            </label>
            {workspacesQuery.isError ? (
              <p className="text-sm text-red-700">
                {workspacesQuery.error instanceof Error ? workspacesQuery.error.message : "Could not load workspaces."}
              </p>
            ) : null}
            {!workspacesQuery.isLoading && availableWorkspaces.length === 0 ? (
              <p className="text-sm text-red-700">
                No workspace is linked to this account yet. Return to the dashboard or seed demo data first.
              </p>
            ) : null}

            <div className="grid gap-4 md:grid-cols-2">
              <label className="grid gap-2 text-sm text-foreground">
                Project name
                <input
                  className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                  value={formState.name}
                  onChange={(event) => setFormState((current) => ({ ...current, name: event.target.value }))}
                  placeholder="Skool Software Camp"
                />
              </label>
              <label className="grid gap-2 text-sm text-foreground">
                Slug
                <input
                  className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                  value={formState.slug}
                  onChange={(event) => setFormState((current) => ({ ...current, slug: event.target.value }))}
                  placeholder="skool-software-camp"
                />
              </label>
            </div>

            <label className="grid gap-2 text-sm text-foreground">
              Description
              <textarea
                className="min-h-24 rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                value={formState.description}
                onChange={(event) => setFormState((current) => ({ ...current, description: event.target.value }))}
                placeholder="What content will this project organize?"
              />
            </label>

            {currentStep === 1 ? (
              <div className="grid gap-4">
                <div className="grid gap-3 md:grid-cols-3">
                  {sourceChoices.map((choice) => (
                    <button
                      key={choice.value}
                      className={`rounded-3xl border px-4 py-4 text-left transition ${
                        formState.source_type === choice.value ? "border-accent bg-white/90" : "border-border bg-white/60"
                      }`}
                      onClick={() => setFormState((current) => ({ ...current, source_type: choice.value }))}
                      type="button"
                    >
                      <p className="font-medium text-foreground">{choice.label}</p>
                      <p className="mt-2 text-sm leading-6 text-muted">{choice.hint}</p>
                    </button>
                  ))}
                </div>
                <label className="grid gap-2 text-sm text-foreground">
                  Source URL
                  <input
                    className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                    value={formState.source_url}
                    onChange={(event) => setFormState((current) => ({ ...current, source_url: event.target.value }))}
                    placeholder="https://youtube.com/playlist?list=..."
                  />
                </label>
                <label className="grid gap-2 text-sm text-foreground">
                  Access mode
                  <select
                    className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                    value={formState.access_mode}
                    onChange={(event) => setFormState((current) => ({ ...current, access_mode: event.target.value }))}
                  >
                    <option value="official_api">Official API / documented export</option>
                    <option value="interactive_oauth">Interactive user authorization</option>
                    <option value="manual_upload">Manual upload / import</option>
                  </select>
                </label>
              </div>
            ) : null}

            {currentStep === 2 ? (
              <div className="grid gap-3">
                {mediaChoices.map((choice) => (
                  <button
                    key={choice.value}
                    className={`rounded-3xl border px-4 py-4 text-left transition ${
                      formState.media_strategy === choice.value ? "border-accent bg-white/90" : "border-border bg-white/60"
                    }`}
                    onClick={() => setFormState((current) => ({ ...current, media_strategy: choice.value }))}
                    type="button"
                  >
                    <p className="font-medium text-foreground">{choice.label}</p>
                    <p className="mt-2 text-sm leading-6 text-muted">{choice.hint}</p>
                  </button>
                ))}
              </div>
            ) : null}

            {currentStep === 3 ? (
              <div className="grid gap-4">
                <label className="flex items-center gap-3 rounded-3xl border border-border bg-white/70 px-4 py-4 text-sm text-foreground">
                  <input
                    checked={formState.google_enabled}
                    onChange={(event) => setFormState((current) => ({ ...current, google_enabled: event.target.checked }))}
                    type="checkbox"
                  />
                  Enable Google Classroom and Drive setup
                </label>
                <label className="grid gap-2 text-sm text-foreground">
                  Drive folder strategy
                  <select
                    className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                    value={formState.drive_folder_strategy}
                    onChange={(event) => setFormState((current) => ({ ...current, drive_folder_strategy: event.target.value }))}
                  >
                    <option value="create_new">Create a dedicated folder</option>
                    <option value="select_existing">Select an existing folder</option>
                  </select>
                </label>
                <label className="grid gap-2 text-sm text-foreground">
                  Classroom mode
                  <select
                    className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                    value={formState.classroom_mode}
                    onChange={(event) => setFormState((current) => ({ ...current, classroom_mode: event.target.value }))}
                  >
                    <option value="draft_review">Draft review mode</option>
                    <option value="publish_now">Publish immediately</option>
                  </select>
                </label>
              </div>
            ) : null}

            {currentStep === 4 ? (
              <div className="grid gap-4">
                <label className="flex items-center gap-3 rounded-3xl border border-border bg-white/70 px-4 py-4 text-sm text-foreground">
                  <input
                    checked={formState.ai_enabled}
                    onChange={(event) => setFormState((current) => ({ ...current, ai_enabled: event.target.checked }))}
                    type="checkbox"
                  />
                  Enable a project-specific AI tutor
                </label>
                <div className="grid gap-4 md:grid-cols-2">
                  <label className="grid gap-2 text-sm text-foreground">
                    Embedding model
                    <input
                      className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                      value={formState.embedding_model}
                      onChange={(event) => setFormState((current) => ({ ...current, embedding_model: event.target.value }))}
                    />
                  </label>
                  <label className="grid gap-2 text-sm text-foreground">
                    Chat model
                    <input
                      className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                      value={formState.chat_model}
                      onChange={(event) => setFormState((current) => ({ ...current, chat_model: event.target.value }))}
                    />
                  </label>
                </div>
                <label className="grid gap-2 text-sm text-foreground">
                  Citation behavior
                  <select
                    className="rounded-2xl border border-border bg-white/80 px-4 py-3 outline-none"
                    value={formState.citation_behavior}
                    onChange={(event) => setFormState((current) => ({ ...current, citation_behavior: event.target.value }))}
                  >
                    <option value="required">Always cite source material</option>
                    <option value="optional">Show citations on demand</option>
                  </select>
                </label>
              </div>
            ) : null}

            {error ? <p className="text-sm text-red-700">{error}</p> : null}
            {!error && currentStep === 4 && !canCreateProject ? (
              <p className="text-sm text-muted">
                Choose a workspace and fill in a valid project name and slug before creating the project.
              </p>
            ) : null}

            <div className="mt-2 flex flex-wrap gap-3">
              <button
                className="rounded-2xl border border-border px-4 py-3 text-sm text-foreground disabled:opacity-50"
                disabled={currentStep === 1}
                onClick={() => setCurrentStep((step) => Math.max(1, step - 1))}
                type="button"
              >
                Back
              </button>
              {currentStep < 4 ? (
                <button
                  className="rounded-2xl bg-accent px-4 py-3 text-sm text-white"
                  onClick={() => setCurrentStep((step) => Math.min(4, step + 1))}
                  type="button"
                >
                  Next step
                </button>
              ) : (
                <button
                  className="rounded-2xl bg-accent px-4 py-3 text-sm text-white disabled:opacity-60"
                  disabled={!canCreateProject}
                  onClick={() => {
                    setError(null);
                    createProjectMutation.mutate();
                  }}
                  type="button"
                >
                  {createProjectMutation.isPending ? "Creating project..." : "Create project"}
                </button>
              )}
            </div>
          </div>
        </section>
      </section>
    </main>
  );
}

function getProjectValidationMessage(
  issue: { message: string; path: Array<string | number> },
  workspaceCount: number,
): string {
  const field = issue.path[0];

  if (field === "workspace_id") {
    return workspaceCount === 0
      ? "No workspace is linked to this account yet. Seed demo data or create a workspace first."
      : "Choose a workspace before creating the project.";
  }

  if (field === "name") {
    return "Enter a project name with at least 2 characters.";
  }

  if (field === "slug") {
    return "Enter a project slug with at least 2 characters.";
  }

  return issue.message;
}
