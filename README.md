# CourseMigrate Foundation

CourseMigrate is an invite-only educational content migration platform for authorized workspace teams. This repository now contains a safe, production-minded Phase 1 foundation that replaces unsafe automation ideas with compliant, user-authorized integrations.

## What is included

- A monorepo layout for `web`, `api`, and `worker`
- A safe product specification and architecture notes
- A FastAPI backend foundation with whitelist-only authentication and workspace isolation primitives
- A Next.js App Router frontend shell with login, dashboard, and 4-step project wizard scaffolding
- Docker and local development scaffolding for PostgreSQL, Redis, API, worker, and web
- Initial tests covering authentication and workspace scoping behavior

## What is intentionally not included

The original prompt requested browser stealth, Cloudflare bypass, stored-cookie login replay to avoid MFA, and forced media extraction from restricted sources. Those behaviors are not implemented here.

CourseMigrate only supports:

- Official APIs
- Documented export flows
- User-provided content uploads
- User-consented interactive authentication flows
- Reauthentication when a provider requires MFA or a fresh login

## Repository layout

```text
apps/
  api/        FastAPI app, SQLAlchemy models, Alembic, tests
  web/        Next.js App Router application
  worker/     Celery worker and background jobs
docs/         Product specification and architecture notes
infra/        Docker, Kubernetes, and CI scaffolding
packages/     Shared TypeScript packages
scripts/      Seed and helper scripts
```

## Quick start

1. Install local tooling:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -e apps/api[dev] -e apps/worker
   corepack enable
   pnpm install --no-frozen-lockfile
   ```

2. Copy environment files:

   ```bash
   cp apps/api/.env.example apps/api/.env
   cp apps/web/.env.example apps/web/.env.local
   cp apps/worker/.env.example apps/worker/.env
   ```

3. Start local infrastructure:

   ```bash
   docker compose up --build
   ```

4. Seed a whitelist entry and demo data:

   ```bash
   .venv/bin/python scripts/seed_demo.py
   ```

5. Open:

- Web: `http://localhost:3000`
- API docs: `http://localhost:8000/docs`

## Phase 1 scope

This foundation focuses on:

- whitelist-only access
- workspace and project isolation
- a 4-step setup wizard
- a compliant YouTube/manual ingestion path placeholder
- audit logging primitives
- scheduler and worker scaffolding

Future phases can extend adapters, Google integrations, transcription, vector indexing, and notifications without relying on unsafe bypass behavior.
