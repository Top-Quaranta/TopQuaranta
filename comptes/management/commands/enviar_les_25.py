"""Working-day mail to staff: today's 25 pending songs are waiting.

    python manage.py enviar_les_25 [--send]

DRY-RUN by default. Says nothing when the queue is empty. The list and
its order are the page's own (`music.services.cua_del_dia`).

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

import datetime

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from comptes.notifications import _send, _staff_emails
from music.models import HistorialRevisio, VideoPerAparellar
from music.services import cua_del_dia
from web.api.staff.avui import AUTOMATICS, _url_llista


class Command(BaseCommand):
    help = "Avisa staff que les 25 cançons del dia esperen. --send per enviar."

    def add_arguments(self, parser):
        parser.add_argument("--send", action="store_true")

    def handle(self, *args, **opts):
        qs = cua_del_dia()
        cua = qs.count()
        # Videos nobody could put on a song (rule, then assisted pass):
        # they would otherwise wait in the panel for someone to drop by.
        dubtes = list(
            VideoPerAparellar.objects.filter(resolt_at__isnull=True).select_related(
                "artista"
            )[:5]
        )
        n_dubtes = VideoPerAparellar.objects.filter(resolt_at__isnull=True).count()
        if not cua and not n_dubtes:
            self.stdout.write("Cua buida: res a enviar.")
            return
        ahir = (
            HistorialRevisio.objects.filter(
                created_at__date=timezone.localdate() - datetime.timedelta(days=1)
            )
            .exclude(motiu__in=AUTOMATICS)
            .count()
        )
        self.stdout.write(
            f"{cua} a la cua; ahir {ahir} decidides; {n_dubtes} vídeos dubtosos."
        )
        if opts["send"]:
            _send(
                subject="TopQuaranta · les 25 de hui",
                template="comptes/email_staff_les_25.html",
                context={
                    "cua": cua,
                    "primeres": list(qs[:5]),
                    "ahir": ahir,
                    "url": f"{settings.SITE_URL}/staff/avui",
                    "spotify_url": _url_llista(),
                    "dubtes": dubtes,
                    "n_dubtes": n_dubtes,
                    "dubtes_url": f"{settings.SITE_URL}/staff/videos-dubtosos",
                },
                to=_staff_emails(),
            )
            self.stdout.write("Enviat.")
