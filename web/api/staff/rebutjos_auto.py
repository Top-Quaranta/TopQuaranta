"""Staff: the songs the system rejected on its own, and the way back.

A sample to audit the two rules (`music.services.auto_rebutjar_*`)
and a one-click undo for each row.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

import datetime

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from music.constants import MOTIU_AUTO_ALTRE_ARTISTA, MOTIUS_REBUIG_AUTO
from music.models import Canco, HistorialRevisio
from music.services import desfer_rebuig_auto
from web.api.staff._common import IsStaff


@api_view(["GET"])
@permission_classes([IsStaff])
def rebutjos_auto_list(request: Request) -> Response:
    """Counts, and a random sample of the still-standing automatic
    rejections (default: 20 from the last 7 days)."""
    dies = int(request.GET.get("dies") or 7)
    base = HistorialRevisio.objects.filter(
        decisio="rebutjada", motiu__in=MOTIUS_REBUIG_AUTO
    )
    recents = base.filter(
        reconsiderada=False,
        created_at__gte=timezone.now() - datetime.timedelta(days=dies),
    )
    mostra = list(recents.order_by("?")[:20])
    per_isrc = {
        c.isrc: c
        for c in Canco.objects.filter(
            isrc__in=[h.canco_isrc for h in mostra if h.canco_isrc]
        )
    }
    files = []
    for h in mostra:
        c = per_isrc.get(h.canco_isrc)
        files.append(
            {
                "pk": h.pk,
                "canco": h.canco_nom,
                "artista": h.artista_nom,
                "album": h.album_nom,
                "data": h.created_at.date().isoformat(),
                "altre_artista": h.motiu == MOTIU_AUTO_ALTRE_ARTISTA,
                "llengua": c.whisper_lang if c else "",
                "seguretat": round(c.whisper_p, 2) if c and c.whisper_p else None,
                "deezer_id": h.canco_deezer_id,
                "preview_url": c.preview_url if c else "",
            }
        )
    return Response(
        {
            "total": base.count(),
            "desfets": base.filter(reconsiderada=True).count(),
            "dies": dies,
            "recents": recents.count(),
            "results": files,
        }
    )


@api_view(["POST"])
@permission_classes([IsStaff])
def rebuig_auto_desfer(request: Request, pk: int) -> Response:
    """«This one is in Catalan»: unblock, restore and approve it."""
    h = get_object_or_404(
        HistorialRevisio, pk=pk, decisio="rebutjada", motiu__in=MOTIUS_REBUIG_AUTO
    )
    from music.audit import log_staff_action

    with transaction.atomic():
        canco = desfer_rebuig_auto(h)
        log_staff_action(request, "rebutjada_reconsiderada", target=h, auto=True)
    return Response({"ok": True, "aprovada": canco is not None})
