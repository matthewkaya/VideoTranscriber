# CourseMigrate API

FastAPI application providing:

- whitelist-only authentication
- workspace and project management
- setup wizard persistence
- audit logging primitives
- scheduler and sync run scaffolding

## Local run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
