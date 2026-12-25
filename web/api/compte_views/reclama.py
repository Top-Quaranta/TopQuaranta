"""Claiming an artist profile in one step.

Two ways in, one helper:

  * a personal link (`?reclama=<token>`): we send it to the artist's own
    Instagram account, so opening it is the proof. The claim is approved
    on the spot — unless the artist already has a verified manager, in
    which case a leaked or forwarded link only opens a normal request.
  * the «Ets X?» button on an artist page (`?artista=<slug>`): no proof,
    so it opens a pending request for staff — but the visitor no longer
    has to come back, search the artist and write a justification.

Both ride on registration (`register_view`) for new visitors and on
`POST /compte/reclama/` for logged-in ones.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.core import signing
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from comptes.models import UserArtista
from music.models import Artista

SALT = "reclama-artista"
MAX_AGE = 60 * 60 * 24 * 60  # 60 days


def token_reclama(artista) -> str:
    return signing.dumps({"a": artista.pk}, salt=SALT)


def artista_de_token(token: str):
    try:
        pk = int(signing.loads(token or "", salt=SALT, max_age=MAX_AGE)["a"])
    except (signing.BadSignature, KeyError, ValueError, TypeError):
        return None
    return Artista.objects.filter(pk=pk, aprovat=True).first()


def aplica_reclamacio(user, artista, *, per_token: bool) -> UserArtista:
    """Create (or leave) the user's link to the artist. Never downgrades
    an approved link and never reopens a rejected one silently."""
    ua = UserArtista.objects.filter(usuari=user, artista=artista).first()
    if ua and ua.estat in (UserArtista.ESTAT_APROVAT, UserArtista.ESTAT_REBUTJAT):
        return ua
    te_gestor = (
        UserArtista.objects.filter(
            artista=artista, verificat=True, estat=UserArtista.ESTAT_APROVAT
        )
        .exclude(usuari=user)
        .exists()
    )
    aprovar = per_token and not te_gestor
    if ua is None:
        ua = UserArtista(usuari=user, artista=artista)
    ua.sollicitud_text = ua.sollicitud_text or (
        "Enllaç personal enviat al compte d'Instagram de l'artista."
        if per_token
        else "Sol·licitud feta des de la pàgina de l'artista."
    )
    if aprovar:
        ua.estat = UserArtista.ESTAT_APROVAT
        ua.verificat = True
        ua.aprovat_at = timezone.now()
    ua.save()

    from analytics.events import register as _register_event
    from comptes.notifications import notify_admins_nova_solicitud_gestio

    _register_event("solicitud_gestor_crear", dim1="enllac" if aprovar else "boto")
    notify_admins_nova_solicitud_gestio(ua)
    return ua


def reclama_des_del_registre(user, data) -> None:
    """Called by `register_view` right after creating the account."""
    artista = artista_de_token(data.get("reclama") or "")
    if artista is not None:
        ua = aplica_reclamacio(user, artista, per_token=True)
        # What they wrote on the year page while claiming. Only into an
        # empty field and only when the link made them the manager: a
        # forwarded link never rewrites a profile.
        bio = (data.get("bio") or "").strip()[:2000]
        if bio and ua.verificat and not artista.bio:
            artista.bio = bio
            artista.save(update_fields=["bio"])
        return
    slug = (data.get("artista") or "").strip()
    if slug:
        artista = Artista.objects.filter(slug=slug, aprovat=True).first()
        if artista is not None:
            aplica_reclamacio(user, artista, per_token=False)


@api_view(["GET"])
@permission_classes([AllowAny])
def reclama_info(request: Request) -> Response:
    """Who a personal link is for (so the sign-up form can say so)."""
    artista = artista_de_token(request.GET.get("token") or "")
    if artista is None:
        return Response({"valid": False})
    return Response(
        {"valid": True, "artista": {"nom": artista.nom, "slug": artista.slug}}
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def reclama_aplicar(request: Request) -> Response:
    """A logged-in user opens their personal link."""
    artista = artista_de_token((request.data or {}).get("token") or "")
    if artista is None:
        return Response({"error": "Enllaç no vàlid o caducat."}, status=400)
    ua = aplica_reclamacio(request.user, artista, per_token=True)
    return Response({"ok": True, "estat": ua.estat, "artista_slug": artista.slug})
