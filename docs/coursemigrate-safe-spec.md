# CourseMigrate Safe Specification

## Product summary

CourseMigrate is an invite-only educational content migration, synchronization, indexing, and AI tutor platform for explicitly authorized users.

The system supports:

- whitelist-based access
- workspace-level isolation
- a guided project setup wizard
- official source integrations and documented exports
- draft-first publishing into Google Classroom
- artifact storage in Google Drive
- transcript and metadata indexing
- JSON and CSV export
- embeddable project-specific tutor widgets
- scheduled jobs
- notifications
- audit logging
- cleanup of temporary files
- operational observability

## Safety-aligned automation rules

CourseMigrate must only use:

- official APIs
- documented export features
- user-uploaded files
- user-consented interactive authentication flows

CourseMigrate must not:

- bypass anti-bot protections
- bypass MFA or step-up authentication
- reuse session state to avoid reauthentication requirements imposed by providers
- extract media that the workspace owner is not authorized to access
- evade source platform access controls

If a provider requires reauthentication, MFA, or a fresh approval flow, automation pauses and the workspace administrator must complete the required action in the UI.

## Source handling policy

- `YouTube`: Prefer official public metadata and caption mechanisms when allowed by the source and the workspace owner.
- `Circle`, `Skool`, and similar communities: Use official APIs or provider-approved export flows. If no compliant automation path exists, the product must fall back to metadata-only, link-only, or user-uploaded export ingestion.
- Protected media: Only process user-uploaded files or content retrieved through provider-approved methods.

## Phase 1 build target

This repository foundation implements:

- whitelist-only login
- workspace and project data scoping
- a 4-step project wizard
- a source configuration model for compliant adapters
- scheduler and worker scaffolding
- audit logging primitives
- Docker-based local development

Future phases may expand adapter depth, Google integrations, transcription, indexing, and widgets on top of the same safety model.
