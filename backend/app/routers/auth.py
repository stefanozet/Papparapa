"""Parent registration (email verification), login and password recovery."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import mailer, models, schemas
from ..config import (
    APP_BASE_URL,
    EMAIL_VERIFICATION_TTL_SECONDS,
    PASSWORD_RESET_TTL_SECONDS,
)
from ..database import get_db
from ..security import (
    consume_action_token,
    create_action_token,
    create_token,
    get_current_parent,
    hash_password,
    verify_password,
)

router = APIRouter(tags=["auth"])


def _send_verification_link(parent: models.Parent) -> None:
    token = create_action_token(parent, "verify", EMAIL_VERIFICATION_TTL_SECONDS)
    link = f"{APP_BASE_URL}/?action=verify&token={token}"
    mailer.send_verification_email(parent.email, link)


@router.post("/auth/register", response_model=schemas.MessageOut, status_code=202)
def register(payload: schemas.RegisterIn, db: Session = Depends(get_db)):
    email = payload.email.lower()
    parent = db.query(models.Parent).filter(models.Parent.email == email).first()
    if parent and parent.email_verified:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    if parent is None:
        parent = models.Parent(email=email)
        db.add(parent)
    else:
        # Unverified account registering again: treat it as "resend the
        # link" and invalidate whatever link was sent before.
        parent.token_version += 1
    db.commit()
    db.refresh(parent)
    _send_verification_link(parent)
    return schemas.MessageOut(message="Controlla la tua email per completare la registrazione.")


@router.post("/auth/verify", response_model=schemas.TokenOut)
def verify_email(payload: schemas.NewPasswordIn, db: Session = Depends(get_db)):
    parent = consume_action_token(payload.token, "verify", db)
    parent.password_hash = hash_password(payload.password)
    parent.email_verified = True
    parent.token_version += 1
    db.commit()
    return schemas.TokenOut(access_token=create_token(parent))


@router.post("/auth/login", response_model=schemas.TokenOut)
def login(payload: schemas.LoginIn, db: Session = Depends(get_db)):
    parent = (
        db.query(models.Parent)
        .filter(models.Parent.email == payload.email.lower())
        .first()
    )
    if not parent:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    # An unverified account has no password set yet (empty hash, always
    # rejects) — check this first so the message is actionable instead of
    # a generic "wrong password".
    if not parent.email_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Email not verified yet")
    if not verify_password(payload.password, parent.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return schemas.TokenOut(access_token=create_token(parent))


@router.post("/auth/forgot-password", response_model=schemas.MessageOut)
def forgot_password(payload: schemas.ForgotPasswordIn, db: Session = Depends(get_db)):
    parent = (
        db.query(models.Parent)
        .filter(models.Parent.email == payload.email.lower())
        .first()
    )
    # Same response whether or not the address is registered/verified, so
    # this endpoint can't be used to enumerate accounts.
    if parent and parent.email_verified:
        token = create_action_token(parent, "reset", PASSWORD_RESET_TTL_SECONDS)
        link = f"{APP_BASE_URL}/?action=reset&token={token}"
        mailer.send_password_reset_email(parent.email, link)
    return schemas.MessageOut(
        message="Se l'indirizzo è registrato, riceverai un'email con le istruzioni."
    )


@router.post("/auth/reset-password", response_model=schemas.TokenOut)
def reset_password(payload: schemas.NewPasswordIn, db: Session = Depends(get_db)):
    parent = consume_action_token(payload.token, "reset", db)
    parent.password_hash = hash_password(payload.password)
    parent.token_version += 1
    db.commit()
    return schemas.TokenOut(access_token=create_token(parent))


@router.get("/auth/me", response_model=schemas.ParentOut)
def me(parent: models.Parent = Depends(get_current_parent)):
    return parent
