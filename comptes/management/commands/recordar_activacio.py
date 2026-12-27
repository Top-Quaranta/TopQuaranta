"""Send the activation mail once more to accounts never activated.

Someone who registers (often from a personal claim link, already tied to
their artist) and never clicks the activation link cannot log in, and
nobody told them twice: the first mail may be in spam. One reminder per
account, to every account registered between `DIES` and `MAXIM` days ago
that has not had it: a day the cron does not run delays the reminder, it
does not lose it. Older accounts are left alone — a nudge months later
reads as spam.

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from comptes.models import PerfilUsuari
from comptes.views import _send_verification_email

DIES = 7
MAXIM = 30


class Command(BaseCommand):
    help = "Reenvia una vegada el correu d'activació als comptes de 7 a 30 dies mai activats."

    def handle(self, *args, **opts) -> None:
        ara = timezone.now()
        pendents = (
            get_user_model()
            .objects.filter(
                is_active=False,
                last_login__isnull=True,
                date_joined__lte=ara - datetime.timedelta(days=DIES),
                date_joined__gte=ara - datetime.timedelta(days=MAXIM),
                perfil__recordatori_activacio_at__isnull=True,
            )
            .exclude(email="")
        )
        n = 0
        for user in pendents:
            # Stamp first: a mail that fails is not retried daily forever.
            PerfilUsuari.objects.filter(usuari=user).update(
                recordatori_activacio_at=ara
            )
            _send_verification_email(None, user)
            n += 1
        self.stdout.write(f"Recordatoris d'activació enviats: {n}")
