"""Public artist endpoints for the React SPA.

GET /api/v1/artistes/            — paginated directory with search + territory filter
GET /api/v1/artistes/<slug>/     — artist profile (info + territories + recent rankings + discography)
"""

import datetime

from django.db.models import Exists, Max, OuterRef
from django.shortcuts import get_object_or_404
from django.views.decorators.http import condition
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

from music.models import Album, Artista, Canco
from ranking.models import TopSetmanal
from web.api.search_utils import normalize_search_term, unaccent_field
from web.api.utils import cache_for_anon, paginate


def _artistes_last_modified(request, *args, **kwargs):
    """Most recent Artista.created_at — cheap aggregate (indexed PK
    is implicit; created_at is small enough to scan even unindexed)."""
    return Artista.objects.aggregate(Max("created_at"))["created_at__max"]


def _artistes_etag(request, *args, **kwargs):
    lm = _artistes_last_modified(request, *args, **kwargs)
    if lm is None:
        return None
    qs = request.META.get("QUERY_STRING", "")
    return f'W/"art-{int(lm.timestamp())}-{hash(qs) & 0xffffffff:08x}"'


def _territoris_summary(artista) -> list[str]:
    """Territory codes this artist belongs to (M2M, auto-synced)."""
    return list(artista.territoris.values_list("codi", flat=True).order_by("codi"))


def _localitat_principal(artista) -> dict | None:
    loc = artista.localitats.select_related("municipi__territori").first()
    if loc is None:
        return None
    if loc.municipi:
        return {
            "nom": loc.municipi.nom,
            "comarca": loc.municipi.comarca,
            "territori": loc.municipi.territori_id,
        }
    if loc.localitat_manual:
        return {"nom": loc.localitat_manual, "comarca": "", "territori": "ALT"}
    return None


def _latest_cover(artista) -> str | None:
    """Artist card image — derived from the most recent album cover.

    Artista has no dedicated image field yet; populating one from
    Deezer is a backfill we'll do later. Restrict to albums with at
    least one verified Cançó so a Deezer ID collision (homonym) can't
    surface a cover from material that staff hasn't validated as ours.
    """
    return (
        Album.objects.filter(artista=artista, cancons__verificada=True)
        .exclude(imatge_url="")
        .order_by("-data_llancament")
        .values_list("imatge_url", flat=True)
        .distinct()
        .first()
    )


def _artista_row(artista) -> dict:
    """Compact shape for directory listing."""
    return {
        "pk": artista.pk,
        "nom": artista.nom,
        "slug": artista.slug,
        "genere": artista.genere or "",
        "territoris": _territoris_summary(artista),
        "localitat": _localitat_principal(artista),
        "deezer_id": artista.deezer_id_principal,
        "imatge_url": _latest_cover(artista),
    }


@condition(etag_func=_artistes_etag, last_modified_func=_artistes_last_modified)
@api_view(["GET"])
@permission_classes([AllowAny])
@cache_for_anon(60, key_prefix="artistes")
def artistes_list(request: Request) -> Response:
    """Paginated directory of approved artists.

    Query params (all optional, all compose via AND):
      q          — case-insensitive substring match on name
      territori  — any of PPCC/CAT/VAL/BAL/AND/CNO/FRA/ALG/CAR/ALT
      comarca    — exact comarca name (from /api/v1/localitzacio/comarques/)
      municipi   — exact municipi name
      amb_dones  — "1": percentatge_femeni in {100, 50+} (female-led / mixed)
      nou        — "1": has any album released in the last 365 days
      al_top     — "1": has at least one track ever in TopSetmanal
      page       — 1-based page index (default 1)
      per_page   — items per page (default 40, capped at 100)
    """
    qs = Artista.objects.filter(aprovat=True).prefetch_related(
        "territoris", "localitats__municipi", "deezer_ids"
    )

    territori = (request.GET.get("territori") or "").upper()
    if territori:
        qs = qs.filter(territoris__codi=territori)

    comarca = (request.GET.get("comarca") or "").strip()
    if comarca:
        qs = qs.filter(localitats__municipi__comarca=comarca)

    municipi = (request.GET.get("municipi") or "").strip()
    if municipi:
        qs = qs.filter(localitats__municipi__nom=municipi)

    if (request.GET.get("amb_dones") or "") == "1":
        # Use percentatge_femeni >= 50% (values "100" or "50+").
        qs = qs.filter(percentatge_femeni__in=["100", "50+"])

    if (request.GET.get("nou") or "") == "1":
        # Any album released within the past 365 days.
        cutoff = datetime.date.today() - datetime.timedelta(days=365)
        qs = qs.filter(
            Exists(
                Album.objects.filter(
                    artista=OuterRef("pk"),
                    data_llancament__gte=cutoff,
                )
            )
        )

    if (request.GET.get("al_top") or "") == "1":
        # Nested OuterRef via Canco is buggy here; a direct pk__in over
        # the (~100 artists) set is cheaper and clearer.
        top_artist_ids = TopSetmanal.objects.values_list(
            "canco__artista_id", flat=True
        ).distinct()
        qs = qs.filter(pk__in=top_artist_ids)

    # Sprint S Bloc D pt 3 (2026-05-06): filter by canonical genre.
    # Multi-value: comma-separated list (e.g. `genere=punk,ska,hardcore`).
    # Single value also works (the .split(',') of one item is itself).
    genere = (request.GET.get("genere") or "").strip().lower()
    if genere:
        wanted = [g for g in (g.strip() for g in genere.split(",")) if g]
        if wanted:
            qs = qs.filter(genere_canonical__in=wanted)

    q = (request.GET.get("q") or "").strip()
    if q:
        qs = qs.annotate(_nom_norm=unaccent_field("nom")).filter(
            _nom_norm__contains=normalize_search_term(q)
        )

    # Sort. Default is alphabetical (`nom`); `popularitat` orders by
    # cumulative YouTube views across all the artiste's verified
    # cançons (the same metric the mapa uses to rank). Annotated as
    # `_plays` so it doesn't conflict with any existing field.
    sort = (request.GET.get("sort") or "nom").strip().lower()
    if sort == "popularitat":
        from django.db.models import Sum

        qs = (
            qs.annotate(
                _plays=Sum(
                    "cancons__senyals_youtube__views",
                    default=0,
                )
            )
            .distinct()
            .order_by("-_plays", "nom")
        )
    else:
        qs = qs.distinct().order_by("nom")

    page, meta = paginate(qs, request, default=40, cap=100)
    return Response({"results": [_artista_row(a) for a in page.object_list], **meta})


def _te_gestor(artista) -> bool:
    from comptes.models import UserArtista

    return UserArtista.objects.filter(
        artista=artista, verificat=True, estat=UserArtista.ESTAT_APROVAT
    ).exists()


@api_view(["GET"])
@permission_classes([AllowAny])
def artista_detail(request: Request, slug: str) -> Response:
    """Full artist profile.

    Includes: base info, territories, locations, social links, last
    weeks in the ranking, verified discography. Unapproved artists
    still resolve but with a minimal shape (flagged `aprovat=false`)
    so the client can render the "under review" state.
    """
    artista = get_object_or_404(
        Artista.objects.prefetch_related(
            "territoris", "localitats__municipi", "deezer_ids", "albums"
        ),
        slug=slug,
    )

    base = {
        "pk": artista.pk,
        "nom": artista.nom,
        "slug": artista.slug,
        # Shown as «gestionat per l'artista»: a reason to trust the page
        # and, for other artists, a reason to claim theirs.
        "gestionat": _te_gestor(artista),
        "aprovat": artista.aprovat,
        "genere": artista.genere or "",
        "percentatge_femeni": artista.percentatge_femeni or None,
        "imatge_url": _latest_cover(artista),
        "territoris": _territoris_summary(artista),
        "localitats": [
            {
                "municipi": (
                    {
                        "nom": loc.municipi.nom,
                        "comarca": loc.municipi.comarca,
                        "territori": loc.municipi.territori_id,
                    }
                    if loc.municipi
                    else None
                ),
                "manual": loc.localitat_manual or None,
            }
            for loc in artista.localitats.select_related("municipi").all()
        ],
        "deezer_ids": list(artista.deezer_ids.values_list("deezer_id", flat=True)),
        "spotify_id": artista.spotify_id or None,
        "deezer_nb_fan": artista.deezer_nb_fan,
        "deezer_nb_album": artista.deezer_nb_album,
        "social": {
            field: getattr(artista, field) or None
            for field, _ in Artista.SOCIAL_LINK_FIELDS
            if getattr(artista, field)
        },
    }

    if not artista.aprovat:
        return Response(
            {**base, "historial": [], "discografia": [], "colaboracions": []}
        )

    # Last 10 weeks across any territory.
    historial = list(
        TopSetmanal.objects.filter(canco__artista=artista)
        .select_related("canco")
        .order_by("-setmana", "territori", "posicio")[:50]
    )
    setmanes: dict[datetime.date, list] = {}
    for e in historial:
        setmanes.setdefault(e.setmana, []).append(
            {
                "territori": e.territori,
                "posicio": e.posicio,
                "canco_nom": e.canco.nom if e.canco else e.canco_nom_snapshot,
                "canco_slug": e.canco.slug if e.canco else None,
                "canco_album_slug": (
                    e.canco.album.slug if e.canco and e.canco.album else None
                ),
            }
        )
    historial_out = [
        {"setmana": s.isoformat(), "entries": v}
        for s, v in sorted(setmanes.items(), reverse=True)[:10]
    ]

    discografia = list(
        artista.albums.filter(cancons__verificada=True)
        .prefetch_related("cancons")
        .distinct()
        .order_by("-data_llancament")
    )
    disco_out = [
        {
            "slug": a.slug,
            "nom": a.nom,
            "data_llancament": (
                a.data_llancament.isoformat() if a.data_llancament else None
            ),
            "imatge_url": getattr(a, "imatge_url", None) or None,
            "n_cancons": a.cancons.filter(verificada=True).count(),
        }
        for a in discografia
    ]

    # Col·laboracions — verified Cançons where this artist appears as
    # `artistes_col` (i.e. the main artist is somebody else). One row
    # per cançó so collabs on multi-guest albums don't get folded.
    # Excludes tracks where the artist is also the main artist (D5).
    colaboracions_qs = (
        Canco.objects.filter(artistes_col=artista, verificada=True)
        .exclude(artista=artista)
        .select_related("artista", "album")
        .order_by("-data_llancament", "nom")[:50]
    )
    colaboracions_out = [
        {
            "canco_slug": c.slug,
            "canco_nom": c.nom,
            "data_llancament": (
                c.data_llancament.isoformat() if c.data_llancament else None
            ),
            "album_slug": c.album.slug if c.album_id else None,
            "album_nom": c.album.nom if c.album_id else None,
            "imatge_url": (
                getattr(c.album, "imatge_url", None) or None if c.album_id else None
            ),
            "artista_principal_nom": c.artista.nom if c.artista_id else None,
            "artista_principal_slug": c.artista.slug if c.artista_id else None,
        }
        for c in colaboracions_qs
    ]

    # "Newly entered the top" signal for the public badge (Slice F3):
    # a cançó of this artist sits in the latest PPCC (Global) week whose
    # canco_id was absent the previous week. Same derivation as the top
    # arrows (reuses web.api.top_views._prev_week_positions); read-only,
    # never touches scoring.
    from web.api.top_views import _prev_week_positions

    entrat_al_top = False
    latest_ppcc = (
        TopSetmanal.objects.filter(territori="PPCC")
        .order_by("-setmana")
        .values_list("setmana", flat=True)
        .first()
    )
    if latest_ppcc:
        prev = _prev_week_positions("PPCC", latest_ppcc)
        cur_ids = TopSetmanal.objects.filter(
            territori="PPCC", setmana=latest_ppcc, canco__artista=artista
        ).values_list("canco_id", flat=True)
        entrat_al_top = any(cid not in prev for cid in cur_ids)

    return Response(
        {
            **base,
            "entrat_al_top": entrat_al_top,
            "historial": historial_out,
            "discografia": disco_out,
            "colaboracions": colaboracions_out,
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def artista_any(request: Request, slug: str, year: int) -> Response:
    """«El <any> de X als tops»: the public year page of an artist.

    Besides the summary it says what is still missing from the profile —
    that list is the honest reason to ask the artist to claim it.
    """
    from comptes.models import UserArtista
    from ranking.resum_any import resum

    artista = get_object_or_404(Artista, slug=slug, aprovat=True)
    r = resum(artista, year)
    pendents = Canco.objects.filter(
        artista=artista, verificada=False, activa=True
    ).count()
    falta = []
    if pendents:
        falta.append(
            f"{pendents} cançó pendent de confirmar"
            if pendents == 1
            else f"{pendents} cançons pendents de confirmar"
        )
    if not artista.imatge_url:
        falta.append("una foto de l'artista")
    if not artista.bio:
        falta.append("la biografia")
    if not artista.genere_canonical and not artista.genere:
        falta.append("el gènere")
    if not artista.instagram_url:
        falta.append("l'enllaç d'Instagram")
    return Response(
        {
            "artista": {
                "pk": artista.pk,
                "nom": artista.nom,
                "slug": artista.slug,
                "imatge_url": artista.imatge_url,
                "territoris": list(artista.territoris.values_list("codi", flat=True)),
            },
            "any": year,
            "resum": r,
            "falta": falta,
            "te_gestor": UserArtista.objects.filter(
                artista=artista, verificat=True, estat=UserArtista.ESTAT_APROVAT
            ).exists(),
        }
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def artista_any_imatge(request: Request, slug: str, year: int, n: int):
    """One of the two share cards of the year page, as a JPEG story."""
    import io

    from django.http import Http404, HttpResponse

    from ranking.resum_any import resum
    from social import any_card

    artista = get_object_or_404(Artista, slug=slug, aprovat=True)
    r = resum(artista, year)
    if r is None or n not in any_card.BUILDERS:
        raise Http404
    territori = artista.territoris.values_list("codi", flat=True).first()
    img = any_card.BUILDERS[n](artista.nom, artista.slug, year, r, territori)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    resp = HttpResponse(buf.getvalue(), content_type="image/jpeg")
    resp["Cache-Control"] = "public, max-age=3600"
    resp["Content-Disposition"] = (
        f'inline; filename="topquaranta-{year}-{artista.slug}-{n}.jpg"'
    )
    return resp


@api_view(["GET"])
@permission_classes([AllowAny])
@cache_for_anon(600, key_prefix="segell_any")
def segell_any(request: Request, slug: str, year: int) -> Response:
    """«El <any> de <segell> als tops»: the label's songs on the charts."""
    from django.http import Http404

    from ranking.resum_segell import resum

    r = resum(slug, year)
    if r is None:
        raise Http404
    return Response({"slug": slug, "any": year, **r})
