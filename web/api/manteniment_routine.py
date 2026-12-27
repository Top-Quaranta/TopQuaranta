"""Token-authed endpoints for the daily maintenance cloud routine.

A cloud routine cannot reach the server or the database, so this is its
whole view of production: one read and two narrow writes.

  GET  /api/v1/manteniment-routine/brief/  → today's work: the YouTube
       videos nobody could put on a song (with the candidate songs and
       the evidence), crons that are not healthy, and a few queue sizes.
  POST /api/v1/manteniment-routine/video/  → settle one doubtful video:
       it is this song's, or it is of none of ours.
  POST /api/v1/manteniment-routine/part/   → mail the day's report, as
       plain text, to staff. The routine never learns the address.

Same bearer token as the newsletter routine (`NEWSLETTER_ROUTINE_TOKEN`:
one cloud environment, one secret). The write can only do what
`/staff/videos-dubtosos` does for a person, and every use is audited
with `via="rutina"` and the routine's stated reason.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

import datetime
from pathlib import Path

from django.core.mail import send_mail
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from comptes.notifications import _staff_emails
from ingesta.aparellament_youtube import titol_base
from ingesta.videos_compartits import assigna, creuats
from music.audit import log_staff_action
from music.constants import MOTIU_AUTO_ALTRA_LLENGUA
from music.models import Canco, HistorialRevisio, VideoPerAparellar
from web.api.newsletter_routine import require_routine_token

# Statuses `tq-run` writes that need nobody: it ran, another instance was
# running, or it has not been due yet.
_SANS = {"OK", "SKIPPED_BY_LOCK", "WAITING", ""}


def _crons_malalts() -> list[dict]:
    from web.api.staff.estat import _read_status_file

    out = []
    carpeta = Path("/var/log/topquaranta/status")
    if not carpeta.exists():
        return out
    for f in sorted(carpeta.glob("*.status")):
        if f.stem.startswith("_"):
            continue
        p = _read_status_file(f) or {}
        if (p.get("status") or "") not in _SANS:
            out.append(
                {
                    "cron": f.stem,
                    "estat": p.get("status", ""),
                    "codi_eixida": p.get("exit_code", ""),
                    "darrera_execucio": p.get("last_run", ""),
                    "args": p.get("args", ""),
                }
            )
    return out


def _canco(c: Canco, video_id: str) -> dict:
    return {
        "pk": c.pk,
        "nom": c.nom,
        "album": c.album.nom if c.album_id else "",
        "durada_s": (c.durada_ms or 0) // 1000 or None,
        "data_llancament": (
            c.data_llancament.isoformat() if c.data_llancament else None
        ),
        "isrc": c.isrc,
        "deezer_id": c.deezer_id,
        "aprovada": bool(c.verificada and c.activa),
        "ja_te_art_track": bool(c.youtube_video_id and c.youtube_video_id != video_id),
    }


def _videos() -> list[dict]:
    files = []
    for d in VideoPerAparellar.objects.filter(resolt_at__isnull=True).select_related(
        "artista"
    ):
        base = titol_base(d.titol)
        cancons = [
            c
            for c in Canco.objects.filter(artista=d.artista).select_related("album")
            if titol_base(c.nom) == base
        ]
        files.append(
            {
                "video_id": d.video_id,
                "url": f"https://www.youtube.com/watch?v={d.video_id}",
                "artista": d.artista.nom,
                "titol": d.titol,
                "durada_s": d.durada,
                "album_segons_youtube": d.album,
                "motiu": d.motiu,
                "des_de": d.created_at.date().isoformat(),
                "cancons": [_canco(c, d.video_id) for c in cancons],
            }
        )
    for video_id, cancons in creuats().items():
        files.append(
            {
                "video_id": video_id,
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "artista": cancons[0].artista.nom,
                "titol": "",
                "durada_s": None,
                "album_segons_youtube": "",
                "motiu": "és l'Art Track d'una cançó i un vídeo de canal d'una altra",
                "des_de": None,
                "cancons": [_canco(c, video_id) for c in cancons],
            }
        )
    return files


@api_view(["GET"])
@require_routine_token
def brief(request: Request) -> Response:
    ara = timezone.now()
    pendents = Canco.objects.filter(
        verificada=False, activa=True, artista__aprovat=True
    )
    return Response(
        {
            "data": timezone.localdate().isoformat(),
            "videos_dubtosos": _videos(),
            "crons_malalts": _crons_malalts(),
            "xifres": {
                "cancons_pendents": pendents.count(),
                "decidides_a_ma_ahir": HistorialRevisio.objects.filter(
                    created_at__date=timezone.localdate() - datetime.timedelta(days=1)
                )
                .exclude(motiu__startswith="auto")
                .count(),
                "rebutjos_automatics_7_dies": HistorialRevisio.objects.filter(
                    motiu=MOTIU_AUTO_ALTRA_LLENGUA,
                    created_at__gte=ara - datetime.timedelta(days=7),
                ).count(),
            },
        }
    )


@api_view(["POST"])
@require_routine_token
def video(request: Request) -> Response:
    """Body: {video_id, canco, motiu}. `canco` null = of none of our
    songs. `motiu` (the evidence, one sentence) is required: a decision
    nobody can audit is not accepted."""
    data = request.data or {}
    video_id = (data.get("video_id") or "").strip()
    motiu = (data.get("motiu") or "").strip()[:300]
    if not motiu:
        return Response({"error": "Cal el motiu de la decisió."}, status=400)
    dubte = VideoPerAparellar.objects.filter(
        video_id=video_id, resolt_at__isnull=True
    ).first()
    if dubte is None and video_id not in creuats():
        return Response({"error": "Aquest vídeo no està en dubte."}, status=404)
    canco = None
    if data.get("canco"):
        canco = Canco.objects.filter(pk=data["canco"]).first()
        # Only a song the brief offered for this video: same artist.
        artista_id = dubte.artista_id if dubte else creuats()[video_id][0].artista_id
        if canco is None or canco.artista_id != artista_id:
            return Response(
                {"error": "La cançó no és de l'artista del vídeo."}, status=400
            )
    assigna(video_id, canco)
    log_staff_action(
        None, "canco_edit", target=canco, video_id=video_id, via="rutina", motiu=motiu
    )
    return Response({"ok": True})


@api_view(["POST"])
@require_routine_token
def part(request: Request) -> Response:
    """Body: {text}. Mails it as written, plain text, to staff only: the
    recipients are ours, never the caller's."""
    # ponytail: no rate limit; the token holder can only write to staff.
    # Add one if the token is ever shared beyond the routine.
    text = ((request.data or {}).get("text") or "").strip()[:1000]
    if not text:
        return Response({"error": "Cal el text del part."}, status=400)
    send_mail("TopQuaranta · la rutina de hui", text, None, _staff_emails())
    return Response({"ok": True})
