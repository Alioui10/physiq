"""Gérer les e-mails récoltés. DATABASE_URL (dans .env) choisit la base.

python -m scripts.emails stats
python -m scripts.emails export emails.csv     → seulement ceux qui ont accepté de recevoir des messages
python -m scripts.emails desinscrire a@b.fr    → ne plus lui écrire
python -m scripts.emails supprimer a@b.fr      → effacer toutes ses données
"""
import csv
import sys

import sqlalchemy as sa

from app.services.access_store import email_key, get_engine, leads


def main(args: list[str]) -> None:
    command, target = (args + ["", ""])[:2]
    with get_engine().begin() as db:
        if command == "stats":
            total = db.scalar(sa.select(sa.func.count()).select_from(leads))
            agreed = db.scalar(sa.select(sa.func.count()).select_from(leads).where(leads.c.marketing_consent))
            print(f"{total} e-mails, dont {agreed} d'accord pour recevoir des messages")
        elif command == "export" and target:
            rows = db.execute(
                sa.select(leads.c.email, leads.c.language, leads.c.marketing_consent_at)
                .where(leads.c.marketing_consent).order_by(leads.c.id)
            ).all()
            with open(target, "w", newline="") as f:
                csv.writer(f).writerows([("email", "langue", "accord_le"), *rows])
            print(f"{len(rows)} e-mails exportés dans {target}")
        elif command in ("desinscrire", "supprimer") and "@" in target:
            where = leads.c.email_key == email_key(target)
            query = leads.delete().where(where) if command == "supprimer" else (
                leads.update().where(where).values(marketing_consent=False, marketing_consent_at=None))
            print(f"{db.execute(query).rowcount} personne(s) concernée(s)")
        else:
            print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
