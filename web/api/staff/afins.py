"""Staff read-only view: artists with a track record of engaging with us.

Nothing is stored here. Every column is counted from a table that
already records the interaction (collab invitations, story probes,
managers, proposals, inbox counts), so the view can never drift from them.

The order is one number, `proximitat`: each interaction is worth its
weight, halved every `SEMIVIDA_DIES`, so a mention last week outranks a
pile of them from two years ago. Having a manager or having been
proposed by a user does not fade.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

import datetime
from collections import defaultdict

from django.conf import settings
from django.db.models import Count
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from comptes.models import PropostaArtista, UserArtista
from music.models import Artista
from social.models import InvitacioColaboracioIG, SenyalDM, SondaStoryIG
from web.api.compte_views.reclama import token_reclama
from web.api.staff._common import IsStaff

SEMIVIDA_DIES = 180
PES_COLLAB = 5
PES_MENCIO = 3
PES_MISSATGE = 2
PES_REACCIO = 1
PES_COMENTARI = 2
PES_LIKE = 0.5
PES_GESTOR = 3
PES_PROPOSAT = 1


@api_view(["GET"])
@permission_classes([IsStaff])
def artistes_afins(request: Request) -> Response:
    """Artists with at least one positive signal, closest first."""
    avui = timezone.localdate()
    punts: dict[int, float] = defaultdict(float)
    ultima: dict[int, datetime.date] = {}

    def suma(artista_id: int, pes: float, dia: datetime.date) -> None:
        punts[artista_id] += pes * 0.5 ** (max((avui - dia).days, 0) / SEMIVIDA_DIES)
        if artista_id not in ultima or dia > ultima[artista_id]:
            ultima[artista_id] = dia

    acceptades: dict[int, int] = defaultdict(int)
    for artista_id, quan in InvitacioColaboracioIG.objects.filter(
        estat=InvitacioColaboracioIG.ESTAT_ACCEPTADA
    ).values_list("artista", "data_invitacio"):
        acceptades[artista_id] += 1
        suma(artista_id, PES_COLLAB, timezone.localtime(quan).date())
    reaccions: dict[int, int] = defaultdict(int)
    for artista_id, dia in SondaStoryIG.objects.filter(reaccio_auto=True).values_list(
        "artista", "data"
    ):
        reaccions[artista_id] += 1
        suma(artista_id, PES_REACCIO, dia)
    dm: dict[int, list[int]] = defaultdict(lambda: [0, 0, 0, 0, 0])
    for s in SenyalDM.objects.all():
        t = dm[s.artista_id]
        t[0] += s.missatges
        t[1] += s.mencions
        t[2] += s.reaccions
        t[3] += s.likes
        t[4] += s.comentaris
        pes = (
            PES_MISSATGE * s.missatges
            + PES_MENCIO * s.mencions
            + PES_REACCIO * s.reaccions
            + PES_LIKE * s.likes
            + PES_COMENTARI * s.comentaris
        )
        suma(s.artista_id, pes, s.data)
    gestors = set(
        UserArtista.objects.filter(estat=UserArtista.ESTAT_APROVAT).values_list(
            "artista_id", flat=True
        )
    )
    proposats = set(
        PropostaArtista.objects.filter(
            estat=PropostaArtista.ESTAT_APROVAT, artista_creat__isnull=False
        ).values_list("artista_creat_id", flat=True)
    )
    for artista_id in gestors:
        punts[artista_id] += PES_GESTOR
    for artista_id in proposats:
        punts[artista_id] += PES_PROPOSAT
    ids = set(punts)
    # Invitations sent, so "2 of 2 accepted" reads differently from "2 of 9".
    convidades = dict(
        InvitacioColaboracioIG.objects.filter(artista__in=ids)
        .values_list("artista")
        .annotate(n=Count("pk"))
    )

    files = []
    for a in Artista.objects.filter(pk__in=ids).only(
        "pk", "nom", "slug", "aprovat", "instagram_url"
    ):
        missatges, mencions, reacc, likes, comentaris = dm.get(a.pk, (0, 0, 0, 0, 0))
        files.append(
            {
                "pk": a.pk,
                "nom": a.nom,
                "slug": a.slug,
                "aprovat": a.aprovat,
                "instagram_url": a.instagram_url,
                "proximitat": round(punts[a.pk], 1),
                "ultima_interaccio": (
                    ultima[a.pk].isoformat() if a.pk in ultima else None
                ),
                "collabs_acceptades": acceptades.get(a.pk, 0),
                "collabs_convidades": convidades.get(a.pk, 0),
                "reaccions_sonda": reaccions.get(a.pk, 0),
                "te_gestor": a.pk in gestors,
                # Ready to paste in a DM when they write to us. Only to
                # the artist's own account: opening it is the proof.
                "enllac_reclama": (
                    f"{settings.SITE_URL}/any/{avui.year}/{a.slug}"
                    f"?reclama={token_reclama(a)}"
                    if a.aprovat and a.pk not in gestors
                    else None
                ),
                "proposat_per_usuari": a.pk in proposats,
                "dm_missatges": missatges,
                "dm_mencions": mencions,
                "dm_reaccions": reacc,
                "likes": likes,
                "comentaris": comentaris,
            }
        )
    files.sort(key=lambda f: (-f["proximitat"], f["nom"].lower()))
    return Response({"results": files})
