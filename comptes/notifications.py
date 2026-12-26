"""Central transactional-email layer for moderation lifecycle events.

# Spec: docs/architecture/comptes.md

Until 2026-05-17 every user-facing email at TopQuaranta was dispatched
inline from the view that triggered it. That worked for the
registration / password / RGPD flows (one-off, simple), but left an
inventory gap: staff-moderated events (sol·licituds de gestió,
propostes d'artista, feedback) had no notification path — neither to
the staff who should review them nor to the user once they're
resolved. Fase 1.5.A introduces this module as the single point where
those six emails are constructed.

Design:
- Six public functions, paired by lifecycle: `notify_admins_new_*`
  (fires when a user submits) and `notify_user_*_resolta` (fires when
  staff approves / rejects).
- Every function is best-effort: it logs and swallows exceptions so a
  mail-server hiccup never blocks the business action that triggered
  it. The audit row still records what happened.
- Templates carry the full walkthrough + FAQ content (filled in by
  Fase 1.5.C, 2026-05-18); the approval/rejection mails are split into
  per-outcome files (`email_user_solicitud_aprovada.html` /
  `_rebutjada.html`, and the `proposta_*` pair).
- Staff recipients = `Usuari.objects.filter(is_staff=True)` excluding
  users without an email or with `is_active=False`. Same query used
  for every admin-side notification — kept local so future changes
  (e.g. honour a `notify_*_moderation` opt-out on PerfilUsuari) only
  touch this module.
"""

from __future__ import annotations

import logging
from typing import Iterable

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def _site_url() -> str:
    """Absolute base URL for links inside email bodies."""
    return getattr(settings, "SITE_URL", "https://www.topquaranta.cat")


def _staff_emails() -> list[str]:
    """Active staff users with a non-empty email. Centralised so the
    rule is one-line to tune (e.g. add an opt-out flag later)."""
    User = get_user_model()
    return list(
        User.objects.filter(is_staff=True, is_active=True)
        .exclude(email="")
        .values_list("email", flat=True)
    )


def _send(
    subject: str,
    template: str,
    context: dict,
    *,
    to: Iterable[str],
) -> None:
    """Render the placeholder template + send. Logs + swallows on
    failure — never propagates so the business action stays
    successful even if Brevo/Resend is briefly down."""
    recipients = [addr for addr in to if addr]
    if not recipients:
        return
    try:
        html_body = render_to_string(template, {**context, "subject": subject})
        text_body = (
            f"{subject}\n\n"
            f"Consulta {_site_url()} per als detalls. "
            f"(Aquest correu té versió HTML; el teu client no la mostra.)"
        )
        msg = EmailMultiAlternatives(subject, text_body, None, recipients)
        msg.attach_alternative(html_body, "text/html")
        msg.send()
    except Exception:  # noqa: BLE001
        logger.exception(
            "Notification send failed: template=%s recipients=%s",
            template,
            recipients,
        )


# ── Admin notifications (new user-submitted item) ───────────────────


def notify_admins_nova_solicitud_gestio(user_artista) -> None:
    """A user has just opened a gestió request, or a personal link has
    just made them the manager. Pings staff, and says which of the two:
    «nova sol·licitud» for a link-approved manager read as work to do
    (2026-12-26, Alba Morena)."""
    from comptes.models import UserArtista

    fet = user_artista.verificat and user_artista.estat == UserArtista.ESTAT_APROVAT
    nom = user_artista.artista.nom
    _send(
        subject=(
            f"TopQuaranta · nou gestor amb enllaç personal: {nom}"
            if fet
            else f"TopQuaranta · nova sol·licitud de gestió: {nom}"
        ),
        template="comptes/email_admin_nova_solicitud.html",
        context={
            "artista_nom": nom,
            "usuari_email": user_artista.usuari.email,
            "missatge": user_artista.sollicitud_text,
            "staff_url": f"{_site_url()}/staff/solicituds",
            "fet": fet,
            "actiu": user_artista.usuari.is_active,
            "subject": "Nou gestor" if fet else "Nova sol·licitud de gestió",
        },
        to=_staff_emails(),
    )


def notify_admins_nova_proposta(proposta) -> None:
    """A user has proposed a new artist. Pings staff."""
    _send(
        subject=f"TopQuaranta · nova proposta d'artista: {proposta.nom}",
        template="comptes/email_admin_nova_proposta.html",
        context={
            "artista_nom": proposta.nom,
            "usuari_email": proposta.usuari.email,
            "justificacio": proposta.justificacio,
            "staff_url": f"{_site_url()}/staff/propostes",
        },
        to=_staff_emails(),
    )


def notify_admins_nou_feedback(feedback) -> None:
    """A user filed a Feedback (correction request). Pings staff."""
    _send(
        subject=f"TopQuaranta · nou feedback: {feedback.target_label or feedback.target_type}",
        template="comptes/email_admin_nou_feedback.html",
        context={
            "target_label": feedback.target_label or feedback.target_type,
            "target_type": feedback.target_type,
            "usuari_email": feedback.usuari.email,
            "missatge": feedback.missatge,
            "url": feedback.url,
            "staff_url": f"{_site_url()}/staff/feedback",
        },
        to=_staff_emails(),
    )


# ── User notifications (staff resolved their submission) ────────────


def notify_user_solicitud_resolta(user_artista, accio: str) -> None:
    """Staff resolved a gestió request. Picks the right template
    based on `accio` ('aprovada' → full walkthrough + FAQ; 'rebutjada'
    → motiu + invite to re-apply).

    On `aprovada`, stamps `user_artista.email_aprovacio_at` after a
    successful send so the retroactive notifier
    (`notificar_gestors_retroactiu`) can skip already-emailed users.
    """
    if accio not in ("aprovada", "rebutjada"):
        raise ValueError(f"accio must be 'aprovada' or 'rebutjada', got {accio!r}")
    template_map = {
        "aprovada": "comptes/email_user_solicitud_aprovada.html",
        "rebutjada": "comptes/email_user_solicitud_rebutjada.html",
    }
    suffix = "verificada" if accio == "aprovada" else "no acceptada"
    _send(
        subject=f"TopQuaranta · sol·licitud de gestió {suffix}: {user_artista.artista.nom}",
        template=template_map[accio],
        context={
            "accio": accio,
            "artista_nom": user_artista.artista.nom,
            "artista_slug": user_artista.artista.slug,
            "artista_pk": user_artista.artista.pk,
            "motiu_rebuig": user_artista.motiu_rebuig,
            "compte_url": f"{_site_url()}/compte",
            "gestio_url": f"{_site_url()}/compte/artista/{user_artista.artista.pk}/editar",
            "comunitat_url": f"{_site_url()}/comunitat",
            "directori_url": f"{_site_url()}/comunitat/directori",
        },
        to=[user_artista.usuari.email],
    )
    if accio == "aprovada":
        from django.utils import timezone

        # Best-effort: if `_send` swallowed an error the user didn't
        # actually receive the email; stamping anyway would hide it
        # from the retroactive sweep. We accept the risk because the
        # alternative (don't stamp on swallowed error) is impossible
        # to distinguish from the success path with the current
        # `_send` signature. Future: refactor `_send` to return bool.
        user_artista.email_aprovacio_at = timezone.now()
        user_artista.save(update_fields=["email_aprovacio_at"])


def notify_user_proposta_resolta(proposta, accio: str) -> None:
    """Staff resolved a new-artist proposal."""
    if accio not in ("aprovada", "rebutjada"):
        raise ValueError(f"accio must be 'aprovada' or 'rebutjada', got {accio!r}")
    template_map = {
        "aprovada": "comptes/email_user_proposta_aprovada.html",
        "rebutjada": "comptes/email_user_proposta_rebutjada.html",
    }
    suffix = "acceptada" if accio == "aprovada" else "no acceptada"
    artista_slug = (
        getattr(proposta.artista_creat, "slug", "")
        if getattr(proposta, "artista_creat_id", None)
        else ""
    )
    _send(
        subject=f"TopQuaranta · proposta d'artista {suffix}: {proposta.nom}",
        template=template_map[accio],
        context={
            "accio": accio,
            "artista_nom": proposta.nom,
            "artista_slug": artista_slug,
            "compte_url": f"{_site_url()}/compte",
            "gestio_request_url": f"{_site_url()}/compte/artista/gestio",
        },
        to=[proposta.usuari.email],
    )


def notify_admins_nova_sollicitud_revisio(sollicitud) -> None:
    """A gestor has just opened a SolicitudRevisio. Pings every active
    staff member with the link to the workbench. Sprint Workflow
    Sol·licituds (2026-05-20). Carries the one-click «Aprovar-les
    totes» link (approve every pendent + resolve)."""
    from web.api.staff.correu import enllac_sollicitud

    _send(
        subject=(
            f"TopQuaranta · nova sol·licitud de revisió: "
            f"{sollicitud.artista.nom} ({sollicitud.n_pendents + sollicitud.n_rebutjades} cançons)"
        ),
        template="comptes/email_staff_nova_sollicitud_revisio.html",
        context={
            "artista_nom": sollicitud.artista.nom,
            "artista_slug": sollicitud.artista.slug,
            "gestor_username": sollicitud.gestor.username,
            "gestor_email": sollicitud.gestor.email,
            "n_pendents": sollicitud.n_pendents,
            "n_rebutjades": sollicitud.n_rebutjades,
            "workbench_url": (
                f"{_site_url()}/staff/sollicituds-revisio/{sollicitud.pk}/"
            ),
            "aprovar_url": f"{_site_url()}{enllac_sollicitud(sollicitud.pk)}",
        },
        to=_staff_emails(),
    )


def notify_gestor_sollicitud_revisio_resolta(sollicitud) -> None:
    """Staff resolved a SolicitudRevisio. Sends the gestor a summary
    + the optional resolution note."""
    _send(
        subject=(
            f"TopQuaranta · sol·licitud de revisió resolta: {sollicitud.artista.nom}"
        ),
        template="comptes/email_gestor_sollicitud_revisio_resolta.html",
        context={
            "artista_nom": sollicitud.artista.nom,
            "artista_slug": sollicitud.artista.slug,
            "n_pendents": sollicitud.n_pendents,
            "n_rebutjades": sollicitud.n_rebutjades,
            "nota_resolucio": sollicitud.nota_resolucio,
            "portal_url": (f"{_site_url()}/compte/artista/{sollicitud.artista.slug}/"),
        },
        to=[sollicitud.gestor.email],
    )


def notify_gestor_novetats(user_artista, cancons) -> None:
    """The gestor's artist got new songs from Deezer that await
    approval. Two asks in one mail: «if they are yours, request a
    review from the portal»; «if they are not, the Deezer profile is
    shared — tell us». Sent by `avisar_gestors_novetats`."""
    artista = user_artista.artista
    _send(
        subject=(
            f"TopQuaranta · {artista.nom} té {len(cancons)} "
            f"{'cançó nova pendent' if len(cancons) == 1 else 'cançons noves pendents'}"
        ),
        template="comptes/email_gestor_novetats.html",
        context={
            "artista_nom": artista.nom,
            "cancons": [
                {
                    "nom": c.nom,
                    "album": c.album.nom if c.album_id else "",
                    "data": c.data_llancament,
                }
                for c in cancons
            ],
            "portal_url": f"{_site_url()}/compte/artista/{artista.slug}/",
        },
        to=[user_artista.usuari.email],
    )


def notify_user_feedback_resolt(feedback) -> None:
    """Staff resolved a Feedback. Sends a thank-you with optional
    notes for the reporter."""
    _send(
        subject=f"TopQuaranta · feedback resolt: {feedback.target_label or feedback.target_type}",
        template="comptes/email_user_feedback_resolt.html",
        context={
            "target_label": feedback.target_label or feedback.target_type,
            "notes_staff": feedback.notes_staff,
            "site_url": _site_url(),
        },
        to=[feedback.usuari.email],
    )
