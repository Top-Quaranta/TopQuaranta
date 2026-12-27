"""An account never activated gets the activation mail once more, at 7 days."""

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
def test_only_the_account_idle_for_seven_days_is_reminded(mailoutbox):
    _usuari("set", 7)
    _usuari("recent", 2)
    _usuari("vell", 30)
    _usuari("actiu", 7, last_login=timezone.now())
    Usuari.objects.filter(username="actiu").update(is_active=True)

    call_command("recordar_activacio")

    (m,) = mailoutbox
    assert m.to == ["set@example.org"]
    assert "/compte/activar/" in m.body
