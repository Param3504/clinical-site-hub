import json
import os
from contextlib import asynccontextmanager
from typing import Any

from fastapi import APIRouter, Body, Depends, FastAPI, Header, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .builder import BuildError, build_site
from .auth import require_admin
from . import config
from .db import Base, engine, get_db
from .images import ImageError, extract_images
from .models import Client, ClinicVersion, now
from .publisher import PublishError, get_publisher
from .schemas import ClientCreate, ClientListItem, DomainIn, ClientOut, DraftOut, PublishOut, VersionOut
from .validation import has_nul, problems, prune, too_deep

MAX_ID = 2**31 - 1


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Clinical Site Hub API", version="0.1.0", lifespan=lifespan)


def configure_cors(target: FastAPI) -> None:
    origins = [o.strip().rstrip("/") for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
    if origins:
        target.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["Authorization", "Content-Type"])


configure_cors(app)


@app.exception_handler(RequestValidationError)
async def invalid_request(_: Request, error: RequestValidationError) -> JSONResponse:
    detail = jsonable_encoder(error.errors())
    try:
        json.dumps(detail, ensure_ascii=False, allow_nan=False).encode()
    except ValueError:
        detail = [{"type": item["type"], "loc": item["loc"], "msg": item["msg"]} for item in detail]
    return JSONResponse({"detail": detail}, status_code=422)


admin = APIRouter(dependencies=[Depends(require_admin)])


def get_client(client_id: int, db: Session = Depends(get_db)) -> Client:
    client = db.get(Client, client_id) if 0 < client_id <= MAX_ID else None
    if not client:
        raise HTTPException(404, "Client not found")
    return client


def limit_draft_size(content_length: int | None = Header(default=None)) -> None:
    if content_length is not None and content_length > config.MAX_DRAFT_BYTES:
        raise HTTPException(413, "Draft is too large")


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@admin.post("/clients", response_model=ClientOut, status_code=201)
def create_client(body: ClientCreate, db: Session = Depends(get_db)) -> Client:
    client = Client(slug=body.slug, name=body.name, draft={})
    db.add(client)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This site address is already taken")
    return client


@admin.get("/clients", response_model=list[ClientListItem])
def list_clients(db: Session = Depends(get_db)) -> list[dict]:
    counts = dict(db.execute(select(ClinicVersion.client_id, func.count()).group_by(ClinicVersion.client_id)).all())
    clients = db.scalars(select(Client).order_by(Client.updated_at.desc()))
    return [{**ClientOut.model_validate(c).model_dump(), "version_count": counts.get(c.id, 0)} for c in clients]


@admin.get("/clients/{client_id}", response_model=ClientOut)
def read_client(client: Client = Depends(get_client)) -> Client:
    return client


@admin.put("/clients/{client_id}/domain", response_model=ClientOut)
def set_domain(body: DomainIn, client: Client = Depends(get_client), db: Session = Depends(get_db)) -> Client:
    if body.custom_domain:
        taken = db.scalar(select(Client.id).where(Client.custom_domain == body.custom_domain, Client.id != client.id))
        if taken:
            raise HTTPException(409, "This domain is already used by another client")
    client.custom_domain = body.custom_domain
    db.commit()
    return client


@admin.get("/clients/{client_id}/draft", response_model=DraftOut)
def read_draft(client: Client = Depends(get_client)) -> dict:
    return {"data": client.draft or {}, "updated_at": client.updated_at}


@admin.put("/clients/{client_id}/draft", response_model=DraftOut)
def save_draft(data: dict[str, Any] = Body(...), _: None = Depends(limit_draft_size), client: Client = Depends(get_client), db: Session = Depends(get_db)) -> dict:
    if too_deep(data):
        raise HTTPException(422, "Draft is nested too deeply")
    try:
        size = len(json.dumps(data, ensure_ascii=False, allow_nan=False).encode())
    except ValueError:
        raise HTTPException(422, "Draft contains text or numbers that cannot be stored") from None
    if has_nul(data):
        raise HTTPException(422, "Draft contains text or numbers that cannot be stored")
    if size > config.MAX_DRAFT_BYTES:
        raise HTTPException(413, "Draft is too large")
    client.draft = data
    brand = data.get("brand") if isinstance(data, dict) else None
    if isinstance(brand, dict) and isinstance(brand.get("name"), str) and brand["name"].strip():
        client.name = brand["name"].strip()[:120].strip()
    db.commit()
    return {"data": client.draft, "updated_at": client.updated_at}


@admin.get("/clients/{client_id}/validate")
def validate_draft(client: Client = Depends(get_client)) -> dict:
    found = problems(prune(client.draft or {}))
    return {"valid": not found, "errors": found}


@admin.get("/clients/{client_id}/versions", response_model=list[VersionOut])
def list_versions(client: Client = Depends(get_client)) -> list[ClinicVersion]:
    return client.versions


@admin.get("/clients/{client_id}/versions/{version}")
def read_version(version: int, client: Client = Depends(get_client), db: Session = Depends(get_db)) -> dict:
    row = None
    if 0 < version <= MAX_ID:
        row = db.scalar(select(ClinicVersion).where(ClinicVersion.client_id == client.id, ClinicVersion.version == version))
    if not row:
        raise HTTPException(404, "Version not found")
    return row.data


@admin.post("/clients/{client_id}/publish", response_model=PublishOut)
def publish(client: Client = Depends(get_client), db: Session = Depends(get_db)) -> dict:
    data = prune(client.draft or {})
    found = problems(data)
    if found:
        raise HTTPException(422, {"message": "Draft is not valid yet", "errors": found})
    try:
        site_data, assets = extract_images(data)
        files = build_site(site_data)
    except ImageError as e:
        raise HTTPException(422, str(e))
    except BuildError as e:
        raise HTTPException(500, str(e))
    files.update(assets)
    if client.custom_domain:
        files["CNAME"] = (client.custom_domain + "\n").encode()
    latest = db.scalar(select(func.max(ClinicVersion.version)).where(ClinicVersion.client_id == client.id)) or 0
    try:
        result = get_publisher().publish(client.slug, files)
    except PublishError as e:
        raise HTTPException(502, str(e))
    db.add(ClinicVersion(client_id=client.id, version=latest + 1, data=data, site_url=result.url))
    client.status = "published"
    client.site_url = result.url
    client.last_published_at = now()
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Another publish for this client just finished, try again")
    return {"client": client, "version": latest + 1}


app.include_router(admin)
