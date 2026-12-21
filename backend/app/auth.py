import hmac
import os

from fastapi import Header, HTTPException


def require_admin(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("ADMIN_TOKEN", "").strip()
    if not expected:
        raise HTTPException(503, "Admin token is not configured")
    scheme, _, supplied = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not hmac.compare_digest(supplied.encode(), expected.encode()):
        raise HTTPException(401, "Invalid or missing token", headers={"WWW-Authenticate": "Bearer"})
