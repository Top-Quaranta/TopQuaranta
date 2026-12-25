"""Tell each manager what happened to their artist since the last mail.

Three independent notices, each sent only when there is something to say:

  decisions  songs the staff approved or rejected (from `HistorialRevisio`),
             and whether an approved release will be in the next «novetats».
  instagram  the artist was mentioned in a story («la cançó del dia») or
             invited as collaborator of a post — the invitation only
             counts if they accept it, and nobody was telling them.
  perfil     once ever: the public profile lacks Instagram, photo or bio.

The first two are digests: the cursor is the previous notice of the same
kind for that user and artist (24 h back the first time). Runs twice a
day so a story mention arrives while the story is still up.

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db.models import Q
from django.utils import timezone

from comptes import avisos
from music.models import Album, HistorialRevisio
from social.models import InvitacioColaboracioIG, SondaStoryIG

MAX_LLISTA = 10
DIES_ESTRENA = 30  # same window the novetats posts use
DIES_PERFIL = 7  # leave a new manager a week before nudging


class Command(BaseCommand):
    help = "Avisa els gestors de decisions sobre cançons, mencions a Instagram i perfil incomplet."

    def add_arguments(self, parser):
        parser.add_argument(
            "--send",
            action="store_true",
            help="Envia de debò. Sense aquest flag, només informa (dry-run).",
        )

    def handle(self, *args, **opts):
        send = bool(opts["send"])
        ara = timezone.now()
        comptador = {"decisions": 0, "instagram": 0, "perfil": 0}
        for ua in avisos.gestors_verificats():
            for tipus, fn in (
                ("decisions", self._decisions),
                ("instagram", self._instagram),
                ("perfil", self._perfil),
            ):
                avis = fn(ua, ara)
                if avis is None:
                    continue
                clau, subject, template, ctx = avis
                self.stdout.write(f"  {tipus}: {ua.usuari.email} ← «{ua.artista.nom}»")
                if send and avisos.envia(
                    ua.usuari, tipus, clau, subject, template, ctx
                ):
                    comptador[tipus] += 1
        self.stdout.write(self.style.SUCCESS(f"Enviats: {comptador}"))
        if not send:
            self.stdout.write(self.style.NOTICE("Sense --send: no s'envia res."))

    def _cursor(self, ua, tipus, ara):
        return avisos.darrer(ua.usuari, tipus, f"{ua.artista_id}:") or ara - timedelta(
            days=1
        )

    def _portal(self, ua) -> str:
        return f"{settings.SITE_URL}/compte/artista/{ua.artista.slug}/"

    def _decisions(self, ua, ara):
        # The history is keyed by name, and names collide: when the row
        # carries a Deezer id it must be one of this artist's.
        seus = list(ua.artista.deezer_ids.values_list("deezer_id", flat=True))
        files = list(
            HistorialRevisio.objects.filter(
                Q(artista_deezer_id__isnull=True) | Q(artista_deezer_id__in=seus),
                artista_nom=ua.artista.nom,
                created_at__gt=self._cursor(ua, "decisions", ara),
            ).order_by("canco_nom")
        )
        if not files:
            return None
        aprovades = [f for f in files if f.decisio == "aprovada"]
        rebutjades = [f for f in files if f.decisio == "rebutjada"]
        # An approved song from a recent release nobody announced yet
        # will be in the next «novetats» post.
        anunciarem = Album.objects.filter(
            artista=ua.artista,
            nom__in={f.album_nom for f in aprovades if f.album_nom},
            anunciat_at__isnull=True,
            data_llancament__gte=ara.date() - timedelta(days=DIES_ESTRENA),
        ).exists()
        ctx = {
            "artista_nom": ua.artista.nom,
            "aprovades": [f.canco_nom for f in aprovades[:MAX_LLISTA]],
            "aprovades_mes": max(0, len(aprovades) - MAX_LLISTA),
            "rebutjades": [f.canco_nom for f in rebutjades[:MAX_LLISTA]],
            "rebutjades_mes": max(0, len(rebutjades) - MAX_LLISTA),
            "anunciarem": anunciarem,
            "portal_url": self._portal(ua),
        }
        return (
            f"{ua.artista_id}:{ara.isoformat()}",
            f"TopQuaranta · novetats de les cançons de {ua.artista.nom}",
            "comptes/email_gestor_decisions.html",
            ctx,
        )

    def _instagram(self, ua, ara):
        des_de = self._cursor(ua, "instagram", ara)
        histories = list(
            SondaStoryIG.objects.filter(
                artista=ua.artista, created_at__gt=des_de
            ).select_related("canco")
        )
        invitacions = InvitacioColaboracioIG.objects.filter(
            artista=ua.artista,
            data_invitacio__gt=des_de,
            estat=InvitacioColaboracioIG.ESTAT_PENDENT,
        ).count()
        if not histories and not invitacions:
            return None
        ctx = {
            "artista_nom": ua.artista.nom,
            "cancons_historia": [h.canco.nom for h in histories if h.canco_id],
            "invitacions": invitacions,
            "instagram_url": "https://www.instagram.com/topquaranta/",
        }
        return (
            f"{ua.artista_id}:{ara.isoformat()}",
            f"TopQuaranta · {ua.artista.nom} ha sortit al nostre Instagram",
            "comptes/email_gestor_instagram.html",
            ctx,
        )

    def _perfil(self, ua, ara):
        a = ua.artista
        if ua.aprovat_at and ua.aprovat_at > ara - timedelta(days=DIES_PERFIL):
            return None
        falta = [
            nom
            for nom, valor in (
                ("l'enllaç d'Instagram", a.instagram_url),
                ("una foto", a.imatge_url),
                ("una biografia", a.bio),
            )
            if not valor
        ]
        if not falta:
            return None
        return (
            str(a.pk),
            f"TopQuaranta · completa el perfil de {a.nom}",
            "comptes/email_gestor_perfil.html",
            {
                "artista_nom": a.nom,
                "falta": falta,
                "falta_instagram": not a.instagram_url,
                "gestio_url": f"{settings.SITE_URL}/compte/artista/{a.pk}/editar",
            },
        )
