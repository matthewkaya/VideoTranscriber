# Architecture Overview

## High-level system

```mermaid
flowchart LR
  User[Authorized User] --> Web[Next.js Web App]
  Web --> API[FastAPI API]
  API --> Postgres[(PostgreSQL)]
  API --> Redis[(Redis)]
  API --> Worker[Celery Worker]
  Worker --> Postgres
  Worker --> Redis
  Worker --> Providers[Official Provider APIs]
```

## Application boundaries

- `apps/web`: Invite-only SaaS frontend, PWA shell, dashboard, project wizard, and operational views.
- `apps/api`: Authentication, RBAC, project orchestration, audit logging, and source configuration APIs.
- `apps/worker`: Background tasks for validation, scans, sync orchestration, exports, cleanup, and notifications.
- `packages/types`: Shared frontend TypeScript types for API payloads and UI models.

## Security principles

- Whitelist-only access with seeded administrators
- Workspace-scoped data access by default
- Secret material encrypted at rest
- Least-privilege provider scopes
- Audited sensitive actions
- Reauthentication required when providers demand it

## Phase 1 assumptions

- Initial ingestion focuses on compliant metadata, captions, and user-uploaded artifacts
- Google, transcription, and vector indexing services are represented by service boundaries and queue hooks
- PostgreSQL and Redis are the source of truth for shared state and background orchestration

## Sequence: Whitelist Activation

```mermaid
sequenceDiagram
  participant User
  participant Web
  participant API
  participant DB as PostgreSQL

  User->>Web: Enter whitelisted email and password
  Web->>API: POST /api/v1/auth/activate
  API->>DB: Verify whitelisted_emails entry
  API->>DB: Create user + audit log
  API-->>Web: Access token
  Web-->>User: Redirect to dashboard
```

## Sequence: Project Wizard Save

```mermaid
sequenceDiagram
  participant User
  participant Web
  participant API
  participant DB as PostgreSQL

  User->>Web: Complete 4-step wizard
  Web->>API: POST /api/v1/projects
  API->>DB: Create project + initial wizard draft
  Web->>API: PUT /api/v1/projects/{workspace}/{project}/wizard
  API->>DB: Persist wizard state + audit log
  API-->>Web: Updated wizard payload
  Web-->>User: Show project creation success
```
