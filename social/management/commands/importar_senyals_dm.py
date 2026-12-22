"""Load per-artist Instagram inbox counts.

    python manage.py importar_senyals_dm senyals.json [--dry-run] [--substitueix]

The file is a JSON list of `[qui, missatges, mencions, reaccions, data]`,
optionally followed by `likes, comentaris` (from the notifications panel).
`qui` is an Instagram handle when it starts with `@`, otherwise the
account's display name. Either way it must point at exactly one approved
artist: a name is not an identity, so anything ambiguous is reported and
skipped rather than guessed.

Rows add up: each `(artista, data)` is one row and a re-import never
lowers a count, so overlapping passes over the inbox are safe. A full
export (`scripts/senyals_dm_instagram.py`) already contains everything,
so load it with `--substitueix`, which clears the table first.

# Spec: docs/architecture/social.md
"""

from __future__ import annotations

import json

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from music.models import Artista, normalitza_nom_homonim
from social.models import SenyalDM


def _candidats(qui: str) -> list[Artista]:
    aprovats = Artista.objects.filter(aprovat=True)
    if qui.startswith("@"):
        h = qui[1:].strip("/")
        return list(
            aprovats.filter(
                Q(instagram_url__iendswith=f"/{h}")
                | Q(instagram_url__iendswith=f"/{h}/")
            )[:2]
        )
    return list(aprovats.filter(nom_normalitzat=normalitza_nom_homonim(qui))[:2])


class Command(BaseCommand):
    help = "Importa els comptadors de missatges directes d'Instagram per artista."

    def add_arguments(self, parser):
        parser.add_argument("fitxer")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument(
            "--substitueix",
            action="store_true",
            help="Esborra tot abans: per a una exportació completa.",
        )

    def handle(self, *args, **opts) -> None:
        with open(opts["fitxer"], encoding="utf-8") as f:
            files = json.load(f)
        desats, sense = 0, []
        with transaction.atomic():
            if opts["substitueix"] and not opts["dry_run"]:
                SenyalDM.objects.all().delete()
            for qui, missatges, mencions, reaccions, data, *mes in files:
                likes, comentaris = (list(mes) + [0, 0])[:2]
                candidats = _candidats(qui)
                if len(candidats) != 1:
                    sense.append(qui)
                    continue
                desats += 1
                if opts["dry_run"]:
                    continue
                fila, _ = SenyalDM.objects.get_or_create(
                    artista=candidats[0], data=data or timezone.localdate()
                )
                fila.missatges = max(fila.missatges, missatges)
                fila.mencions = max(fila.mencions, mencions)
                fila.reaccions = max(fila.reaccions, reaccions)
                fila.likes = max(fila.likes, likes)
                fila.comentaris = max(fila.comentaris, comentaris)
                fila.save()
        self.stdout.write(f"{desats} files amb senyal; {len(sense)} sense casar")
        for qui in sorted(set(sense)):
            self.stdout.write(f"  · {qui}")
