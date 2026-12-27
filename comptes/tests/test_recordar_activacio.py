"""An account never activated gets the activation mail once more, once."""

import datetime

import pytest
from django.core.management import call_command
from django.utils import timezone

from comptes.models import Usuari


def _usuari(nom, dies, **extra):
    u = Usuari.objects.create(
        username=nom, email=f"{nom}@example.org", is_active=False, **extra
    )
    Usuari.objects.filter(pk=u.pk).update(
        date_joined=timezone.now() - datetime.timedelta(days=dies)
    )
    return u


@pytest.mark.django_db
def test_every_account_idle_a_week_or_more_is_reminded_exactly_once(mailoutbox):
    _usuari("set", 7)
    _usuari("nou", 9)  # the cron missed its day 7: it still gets it
    _usuari("recent", 2)
    _usuari("vell", 200)
    _usuari("actiu", 8, last_login=timezone.now())
    Usuari.objects.filter(username="actiu").update(is_active=True)

    call_command("recordar_activacio")
    call_command("recordar_activacio")

    assert sorted(m.to[0] for m in mailoutbox) == [
        "nou@example.org",
        "set@example.org",
    ]
    assert "/compte/activar/" in mailoutbox[0].body
