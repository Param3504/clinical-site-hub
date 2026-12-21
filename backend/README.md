# Backend draft

FastAPI and Postgres API for storing clinic drafts and publishing client sites. The dashboard uses it when built with `VITE_API_URL`.

## Run

```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
ADMIN_TOKEN=choose-a-long-random-value DATABASE_URL=postgresql+psycopg://user:pass@host/db uvicorn app.main:app --reload
```

Without `DATABASE_URL` it uses a local SQLite file, which is fine for trying it out. All `/clients` routes need `Authorization: Bearer <ADMIN_TOKEN>`; they return 503 while `ADMIN_TOKEN` is unset. `/health` stays open. Set `CORS_ORIGINS` (comma separated) to the dashboard origin when the dashboard runs on another host. Draft saves larger than `MAX_DRAFT_BYTES` (default 40 MB) are rejected with 413. Open `/docs` for the interactive API.

## Upgrading an existing database

Missing tables are created on startup, but columns are not added to tables that already exist. A database created before publishing was added needs these once:

```sql
ALTER TABLE clients ADD COLUMN site_url VARCHAR(300);
ALTER TABLE clients ADD COLUMN last_published_at TIMESTAMP WITH TIME ZONE;
ALTER TABLE clients ADD COLUMN custom_domain VARCHAR(253);
ALTER TABLE clinic_versions ADD COLUMN site_url VARCHAR(300);
```

## Test

```
pytest
```

## Design

- A draft is stored as JSON and may be incomplete, so autosave never fails on a half filled form.
- Publishing validates the pruned draft against `schema/clinic.schema.json` and then writes an immutable numbered version.
- Images stay inside the draft as data URLs or base64. On publish they are decoded into `assets/` files (png, jpg, gif, webp or svg; 5 MB each, 25 MB total) and references are rewritten.
- Publishing builds static files with `app/builder.py` and hands them to a publisher. With `GITHUB_TOKEN` and `GITHUB_OWNER` set, `GitHubPublisher` creates the public repo `site-<slug>`, pushes one commit and enables GitHub Pages. Without them, `LocalFolderPublisher` writes to `backend/published/<slug>/`.
- A client may have a `custom_domain`; publishing then adds a `CNAME` file.
- Admin access uses a single bearer token from `ADMIN_TOKEN`.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| POST | /clients | Create a client |
| GET | /clients | List clients with version count, last published time and site URL |
| GET, PUT | /clients/{id}/draft | Read or autosave the draft |
| GET | /clients/{id}/validate | Check the draft against the schema |
| POST | /clients/{id}/publish | Validate, build the site, publish it and create a new version |
| GET | /clients/{id}/versions | List versions |
| GET | /clients/{id}/versions/{n} | Read one version |
| PUT | /clients/{id}/domain | Set or clear the custom domain |
