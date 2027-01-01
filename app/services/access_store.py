"""Free-trial accounts: one e-mail = one free analysis.

Postgres in production (DATABASE_URL), a local SQLite file otherwise.
Photos are never stored here, only the e-mail, consents and usage counters.
"""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Literal, Optional

import sqlalchemy as sa

from app.config import get_settings

Feature = Literal["analyses", "programs", "chats"]

_metadata = sa.MetaData()
leads = sa.Table(
    "leads", _metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("email", sa.String(254), nullable=False, unique=True),  # as typed, lower case
    sa.Column("email_key", sa.String(254), nullable=False, unique=True),  # aliases removed
    sa.Column("language", sa.String(2), nullable=False),
    sa.Column("marketing_consent", sa.Boolean, nullable=False),
    sa.Column("marketing_consent_at", sa.DateTime(timezone=True)),
    sa.Column("token_hash", sa.String(64), nullable=False, unique=True),
    sa.Column("ip_hash", sa.String(64), nullable=False, index=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("analyses_used", sa.Integer, nullable=False, default=0),
    sa.Column("programs_used", sa.Integer, nullable=False, default=0),
    sa.Column("chats_used", sa.Integer, nullable=False, default=0),
)
# Analyses per day, all visitors together: last line of defence for the AI budget.
daily_usage = sa.Table(
    "daily_usage", _metadata,
    sa.Column("day", sa.String(10), primary_key=True),
    sa.Column("analyses", sa.Integer, nullable=False),
)


class TrialUsed(Exception):
    """This e-mail already had its free analysis."""


class TooManySignups(Exception):
    """Too many new e-mails from the same connection today."""


@lru_cache
def get_engine() -> sa.Engine:
    url = get_settings().database_url
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = "postgresql+psycopg://" + url[len(prefix):]
    engine = sa.create_engine(url, pool_pre_ping=True)
    _metadata.create_all(engine)
    return engine


def _hash(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _now() -> datetime:
    return datetime.now(timezone.utc)


def email_key(email: str) -> str:
    """Same key for a.b+test@gmail.com and ab@gmail.com."""
    local, domain = email.lower().split("@")
    local = local.split("+")[0]
    if domain in ("gmail.com", "googlemail.com"):
        local, domain = local.replace(".", ""), "gmail.com"
    return f"{local}@{domain}"


def limit_for(feature: Feature) -> int:
    s = get_settings()
    return {"analyses": s.free_analyses, "programs": s.free_programs, "chats": s.free_chats}[feature]


def start_trial(email: str, marketing_consent: bool, language: str, ip: str) -> str:
    """Create the account, or reopen one whose trial is unused. Returns the session token."""
    key, token, now = email_key(email), secrets.token_urlsafe(32), _now()
    # The day is part of the hash: connections cannot be followed from one day to the next.
    ip_hash = _hash(f"{now.date()}:{ip}")
    with get_engine().begin() as db:
        lead = db.execute(sa.select(leads).where(leads.c.email_key == key)).first()
        if lead:
            # A "yes" to the newsletter is kept even if the trial is already used
            changes = {}
            if marketing_consent and not lead.marketing_consent:
                changes = {"marketing_consent": True, "marketing_consent_at": now}
            used = lead.analyses_used >= limit_for("analyses")
            if not used:
                changes["token_hash"] = _hash(token)
            if changes:
                db.execute(leads.update().where(leads.c.id == lead.id).values(**changes))
        else:
            used = False
            today = db.scalar(
                sa.select(sa.func.count()).select_from(leads)
                .where(leads.c.ip_hash == ip_hash, leads.c.created_at > now - timedelta(days=1))
            )
            if today >= get_settings().max_signups_per_ip:
                raise TooManySignups
            db.execute(leads.insert().values(
                email=email.lower(), email_key=key, language=language, marketing_consent=marketing_consent,
                marketing_consent_at=now if marketing_consent else None, token_hash=_hash(token),
                ip_hash=ip_hash, created_at=now,
            ))
    if used:
        raise TrialUsed
    return token


def remaining(token: Optional[str]) -> Optional[dict[str, int]]:
    """Uses left for each feature, or None if the token is unknown."""
    if not token:
        return None
    with get_engine().connect() as db:
        lead = db.execute(sa.select(leads).where(leads.c.token_hash == _hash(token))).first()
    if not lead:
        return None
    return {f: max(0, limit_for(f) - getattr(lead, f"{f}_used")) for f in ("analyses", "programs", "chats")}


def consume(token: str, feature: Feature) -> bool:
    """Take one use. A single UPDATE, so two simultaneous requests cannot both pass."""
    column = leads.c[f"{feature}_used"]
    with get_engine().begin() as db:
        result = db.execute(
            leads.update()
            .where(leads.c.token_hash == _hash(token), column < limit_for(feature))
            .values({column: column + 1})
        )
        return result.rowcount == 1


def refund(token: str, feature: Feature) -> None:
    column = leads.c[f"{feature}_used"]
    with get_engine().begin() as db:
        db.execute(leads.update().where(leads.c.token_hash == _hash(token), column > 0).values({column: column - 1}))


def take_daily_slot() -> bool:
    """Count one AI call for today. Failed analyses count too: they also cost money."""
    day = _now().date().isoformat()
    dialect = get_engine().dialect.name
    if dialect == "sqlite":
        from sqlalchemy.dialects.sqlite import insert
    else:
        from sqlalchemy.dialects.postgresql import insert
    with get_engine().begin() as db:
        db.execute(insert(daily_usage).values(day=day, analyses=0).on_conflict_do_nothing())
        result = db.execute(
            daily_usage.update()
            .where(daily_usage.c.day == day, daily_usage.c.analyses < get_settings().max_analyses_per_day)
            .values(analyses=daily_usage.c.analyses + 1)
        )
        return result.rowcount == 1
