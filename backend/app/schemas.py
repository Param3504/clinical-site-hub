import re
from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DOMAIN = re.compile(r"^(?=.{4,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
RESERVED = {"home", "services", "hospitals", "contact", "settings", "sidebar", "customize", "upgrade", "downloads", "api", "admin"}


class ClientCreate(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=120)]
    slug: str = Field(min_length=2, max_length=60)

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Name contains characters that cannot be stored")
        return value

    @field_validator("slug")
    @classmethod
    def check_slug(cls, value: str) -> str:
        if not SLUG.fullmatch(value) or value in RESERVED:
            raise ValueError("Use lowercase letters, numbers and hyphens, and avoid reserved words")
        return value


class DomainIn(BaseModel):
    custom_domain: str | None = None

    @field_validator("custom_domain")
    @classmethod
    def check_domain(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().lower()
        if not value:
            return None
        if not DOMAIN.match(value):
            raise ValueError("Enter a valid domain such as clinic.example.com")
        if value == "github.io" or value.endswith(".github.io"):
            raise ValueError("Enter your own domain, not a github.io address")
        return value


class ClientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    name: str
    status: str
    site_url: str | None = None
    last_published_at: datetime | None = None
    custom_domain: str | None = None
    created_at: datetime
    updated_at: datetime


class ClientListItem(ClientOut):
    version_count: int = 0


class DraftOut(BaseModel):
    data: dict[str, Any]
    updated_at: datetime


class VersionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    version: int
    site_url: str | None = None
    created_at: datetime


class PublishOut(BaseModel):
    client: ClientOut
    version: int
