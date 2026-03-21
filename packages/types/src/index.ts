export type TokenResponse = {
  access_token: string;
  token_type: string;
};

export type CurrentUser = {
  id: string;
  email: string;
  full_name: string;
  default_workspace_id: string | null;
};

export type WorkspaceMembership = {
  role: string;
  is_active: boolean;
};

export type Workspace = {
  id: string;
  created_at: string;
  updated_at: string;
  name: string;
  slug: string;
  description: string | null;
  membership: WorkspaceMembership;
};

export type DashboardSummary = {
  workspace_id: string;
  project_count: number;
  pending_projects: number;
  active_schedules: number;
  last_sync_count: number;
};

export type Project = {
  id: string;
  created_at: string;
  updated_at: string;
  workspace_id: string;
  name: string;
  slug: string;
  description: string | null;
  status: string;
  source_type: string;
  lifecycle_stage: string;
};

export type WizardState = {
  id: string;
  created_at: string;
  updated_at: string;
  workspace_id: string;
  project_id: string;
  current_step: number;
  source_payload: Record<string, unknown> | null;
  media_payload: Record<string, unknown> | null;
  google_payload: Record<string, unknown> | null;
  ai_payload: Record<string, unknown> | null;
  completed_steps: string[] | null;
};
