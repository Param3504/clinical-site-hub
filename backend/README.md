# Backend draft

FastAPI and Postgres API for storing clinic drafts. This is a standalone draft and is not connected to the dashboard yet.

## Run

```
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
ADMIN_TOKEN=choose-a-long-random-value DATABASE_URL=postgresql+psycopg://user:pass@host/db uvicorn app.main:app --reload
```

Without `DATABASE_URL` it uses a local SQLite file, which is fine for trying it out. All `/clients` routes need `Authorization: Bearer <ADMIN_TOKEN>`; they return 503 while `ADMIN_TOKEN` is unset. `/health` stays open. Open `/docs` for the interactive API.

## Test

```
pytest
```

## Design

- A draft is stored as JSON and may be incomplete, so autosave never fails on a half filled form.
- Publishing validates the pruned draft against `schema/clinic.schema.json` and then writes an immutable numbered version.
- Image upload is a stub. The `ImageStore` interface in `app/storage.py` is where Cloudflare R2 or S3 signed URLs plug in.
- No authentication yet. Add it before exposing the API.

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
| POST | /clients/{id}/images/upload-url | Signed upload URL (not implemented) |
