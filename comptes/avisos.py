"""Service mails about an artist, to its managers and to whoever proposed it.

One door for all of them: `envia` checks the `AvisEnviat` ledger, renders
the shared layout and adds the one-click opt-out. Recipients come from
`gestors_de` / `proposants_de`, which honour `PerfilUsuari.vol_avis_top`
(the single "mails about my artist" preference).

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

import logging

from django.conf import settings
from django.core import signing
from django.core.mail import EmailMultiAlternatives
from django.db import transaction
from django.template.loader import render_to_string

from comptes.models import AvisEnviat, PropostaArtista, UserArtista

logger = logging.getLogger(__name__)


def unsub_url(user) -> str:
    token = signing.dumps({"u": user.pk}, salt="avis-top-baixa")
    return f"{settings.SITE_URL}/api/v1/compte/baixa-avis-top/?token={token}"


def gestors_verificats():
    """Every verified manager link whose user wants these mails."""
    return (
        UserArtista.objects.filter(
            verificat=True,
            estat=UserArtista.ESTAT_APROVAT,
            usuari__is_active=True,
            usuari__perfil__vol_avis_top=True,
        )
        .exclude(usuari__email="")
        .select_related("usuari", "artista")
        .order_by("pk")
    )


def gestors_de(artista) -> list:
    return [ua.usuari for ua in gestors_verificats().filter(artista=artista)]


def proposants_de(artista) -> list:
    """Users whose approved proposal created this artist."""
    qs = (
        PropostaArtista.objects.filter(
            artista_creat=artista,
            estat=PropostaArtista.ESTAT_APROVAT,
            usuari__is_active=True,
            usuari__perfil__vol_avis_top=True,
        )
        .exclude(usuari__email="")
        .select_related("usuari")
    )
    return list({p.usuari_id: p.usuari for p in qs}.values())


def ja_enviat(usuari, tipus: str, clau: str) -> bool:
    return AvisEnviat.objects.filter(usuari=usuari, tipus=tipus, clau=clau).exists()


def darrer(usuari, tipus: str, prefix: str):
    """When the last notice of this kind went out (digest cursor)."""
    return (
        AvisEnviat.objects.filter(usuari=usuari, tipus=tipus, clau__startswith=prefix)
        .order_by("-created_at")
        .values_list("created_at", flat=True)
        .first()
    )


def envia(
    usuari, tipus: str, clau: str, subject: str, template: str, ctx: dict
) -> bool:
    """Send once. False when this person already got this notice. The
    ledger row and the send share a transaction: a failed send leaves no
    row, so the next run retries."""
    if ja_enviat(usuari, tipus, clau):
        return False
    unsub = unsub_url(usuari)
    html = render_to_string(template, {**ctx, "subject": subject, "unsub_url": unsub})
    text = (
        f"{subject}\n\nConsulta {settings.SITE_URL} per als detalls.\n\n"
        f"Per deixar de rebre aquests avisos: {unsub}\n"
    )
    msg = EmailMultiAlternatives(subject, text, None, [usuari.email])
    msg.attach_alternative(html, "text/html")
    msg.extra_headers["List-Unsubscribe"] = f"<{unsub}>"
    msg.extra_headers["List-Unsubscribe-Post"] = "List-Unsubscribe=One-Click"
    with transaction.atomic():
        AvisEnviat.objects.create(usuari=usuari, tipus=tipus, clau=clau)
        msg.send(fail_silently=False)
    return True
