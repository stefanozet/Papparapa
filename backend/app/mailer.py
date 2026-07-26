"""Minimal transactional email sending (stdlib only).

Without ``PAPPARAPA_SMTP_HOST`` configured, emails are logged instead of
sent — this is what local development and the test suite run against, no
SMTP server required.
"""
from __future__ import annotations

import logging
import smtplib
import ssl
from email.message import EmailMessage

from .config import (
    EMAIL_VERIFICATION_TTL_SECONDS,
    PASSWORD_RESET_TTL_SECONDS,
    SMTP_FROM,
    SMTP_HOST,
    SMTP_PASSWORD,
    SMTP_PORT,
    SMTP_USE_TLS,
    SMTP_USER,
)

logger = logging.getLogger("papparapa.mailer")


def _send(to_email: str, subject: str, body: str) -> None:
    if not SMTP_HOST:
        logger.info("Email non inviata (SMTP non configurato) a %s — %s\n%s", to_email, subject, body)
        return
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = SMTP_FROM
    msg["To"] = to_email
    msg.set_content(body)
    with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=10) as server:
        if SMTP_USE_TLS:
            server.starttls(context=ssl.create_default_context())
        if SMTP_USER:
            server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)


def send_verification_email(to_email: str, link: str) -> None:
    hours = EMAIL_VERIFICATION_TTL_SECONDS // 3600
    _send(
        to_email,
        "Conferma la tua email — Papparapa",
        "Ciao!\n\n"
        "Per completare la registrazione su Papparapa e scegliere la tua "
        f"password, apri questo link (valido {hours} ore):\n\n{link}\n\n"
        "Se non hai richiesto tu la registrazione, ignora pure questa email.",
    )


def send_password_reset_email(to_email: str, link: str) -> None:
    minutes = PASSWORD_RESET_TTL_SECONDS // 60
    _send(
        to_email,
        "Reimposta la password — Papparapa",
        "Ciao!\n\n"
        "Abbiamo ricevuto una richiesta di reimpostazione della password. "
        f"Apri questo link (valido {minutes} minuti) per sceglierne una nuova:\n\n{link}\n\n"
        "Se non hai richiesto tu questa operazione, ignora pure questa email: "
        "la tua password resterà invariata.",
    )
