"""Password hashing and stateless signed tokens (standard-library only)."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from . import models
from .config import SECRET_KEY, TOKEN_TTL_SECONDS
from .database import get_db

_PBKDF2_ROUNDS = 200_000


# --------------------------------------------------------------------------- #
# Password hashing (PBKDF2-HMAC-SHA256)
# --------------------------------------------------------------------------- #
def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _PBKDF2_ROUNDS)
    return f"pbkdf2_sha256${_PBKDF2_ROUNDS}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _algo, rounds, salt_hex, hash_hex = stored.split("$")
        dk = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds)
        )
        return hmac.compare_digest(dk.hex(), hash_hex)
    except Exception:  # malformed hash → treat as mismatch
        return False


# --------------------------------------------------------------------------- #
# Tokens
# --------------------------------------------------------------------------- #
def _b64(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _sign(body: str) -> str:
    return _b64(hmac.new(SECRET_KEY.encode(), body.encode(), hashlib.sha256).digest())


def _encode(payload: dict) -> str:
    body = _b64(json.dumps(payload, separators=(",", ":")).encode())
    return f"{body}.{_sign(body)}"


def _decode(token: str) -> dict:
    """Split, verify the HMAC signature and JSON-decode a token's payload.

    Shared by login tokens and action (verify/reset) tokens, which only
    differ in payload shape and how the result is interpreted.
    """
    try:
        body, sig = token.split(".")
    except ValueError:
        raise ValueError("malformed token") from None
    if not hmac.compare_digest(sig, _sign(body)):
        raise ValueError("bad signature")
    return json.loads(_unb64(body))


def create_token(parent: "models.Parent") -> str:
    payload = {
        "sub": parent.id,
        "ver": parent.token_version,
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    return _encode(payload)


def verify_token(token: str) -> tuple[int, int]:
    """Return ``(parent_id, token_version)`` from a login token."""
    try:
        payload = _decode(token)
    except ValueError:
        raise _auth_error() from None
    if payload.get("exp", 0) < time.time():
        raise _auth_error("Token expired")
    return int(payload["sub"]), int(payload.get("ver", 0))


def _auth_error(detail: str = "Invalid credentials") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


_bearer = HTTPBearer(auto_error=True)


def get_current_parent(
    creds: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
) -> models.Parent:
    parent_id, ver = verify_token(creds.credentials)
    parent = db.get(models.Parent, parent_id)
    # A password change bumps token_version, invalidating tokens issued
    # before it — including this one, if it predates the change.
    if parent is None or parent.token_version != ver:
        raise _auth_error()
    return parent


# --------------------------------------------------------------------------- #
# Action tokens (email verification / password reset) — same signed format
# as login tokens, but carry a ``purpose`` so one can't be used as the other,
# and are single-use because consuming them bumps ``token_version``.
# --------------------------------------------------------------------------- #
def create_action_token(parent: "models.Parent", purpose: str, ttl_seconds: int) -> str:
    payload = {
        "sub": parent.id,
        "purpose": purpose,
        "ver": parent.token_version,
        "exp": int(time.time()) + ttl_seconds,
    }
    return _encode(payload)


def consume_action_token(token: str, purpose: str, db: Session) -> "models.Parent":
    """Validate a verify/reset link and return the target parent.

    Does *not* itself bump ``token_version`` — the caller does that once the
    associated action (setting the password) actually succeeds.
    """
    try:
        payload = _decode(token)
    except ValueError:
        raise _action_error() from None
    if payload.get("purpose") != purpose:
        raise _action_error()
    if payload.get("exp", 0) < time.time():
        raise _action_error("Link scaduto, richiedine uno nuovo")
    parent = db.get(models.Parent, payload.get("sub"))
    if parent is None or parent.token_version != payload.get("ver"):
        raise _action_error()
    return parent


def _action_error(detail: str = "Link non valido o scaduto") -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
