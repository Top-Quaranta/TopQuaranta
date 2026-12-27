"""Send the activation mail once more to accounts never activated.

Someone who registers (often from a personal claim link, already tied to
their artist) and never clicks the activation link cannot log in, and
nobody told them twice: the first mail may be in spam. One reminder,
exactly `DIES` days after registering.

# ponytail: no stamp. The daily cron looks only at accounts created
# exactly DIES days ago, so each gets one reminder; a day the cron does
# not run loses that day's reminders. Add a stamp if that ever matters.

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

import datetime

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from comptes.views import _send_verification_email

DIES = 7


class Command(BaseCommand):
    help = "Reenvia el correu d'activació als comptes creats fa 7 dies i mai activats."

    def handle(self, *args, **opts) -> None:
        dia = timezone.localdate() - datetime.timedelta(days=DIES)
        pendents = (
            get_user_model()
            .objects.filter(
                is_active=False, last_login__isnull=True, date_joined__date=dia
            )
            .exclude(email="")
        )
        for user in pendents:
            _send_verification_email(None, user)
        self.stdout.write(f"Recordatoris d'activació enviats: {len(pendents)}")
