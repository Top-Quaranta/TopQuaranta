from django.urls import path
from django.views.generic import RedirectView

from . import (
    album_views,
    analytics_ingest,
    artistes_views,
    auth_views,
    canco_views,
    compte_views,
    comunitat_views,
    home_views,
    landing_routine,
    manteniment_routine,
    mapa_views,
    newsletter_routine,
    social_public,
    staff_views,
    top_views,
)
from .staff import conversa as staff_conversa
from .staff import correu as staff_correu
from .staff import sollicituds_revisio as staff_sr

app_name = "api"

urlpatterns = [
    # Auth (consumed by the React SPA)
    path("auth/me/", auth_views.me, name="auth_me"),
    path("auth/login/", auth_views.login_view, name="auth_login"),
    path("auth/logout/", auth_views.logout_view, name="auth_logout"),
    path("auth/register/", auth_views.register_view, name="auth_register"),
    path("auth/nova-clau/", auth_views.nova_clau_demana, name="auth_nova_clau"),
    # K1: aggregate-only analytics ingest from the SPA. No PII fields.
    path(
        "analytics/pageview/",
        analytics_ingest.pageview,
        name="analytics_pageview",
    ),
    path("analytics/event/", analytics_ingest.event, name="analytics_event"),
    # ── Newsletter cloud routine (token-authed, NOT staff session) ──
    path(
        "newsletter-routine/brief/",
        newsletter_routine.brief,
        name="newsletter_routine_brief",
    ),
    path(
        "newsletter-routine/esborrany/",
        newsletter_routine.esborrany,
        name="newsletter_routine_esborrany",
    ),
    # ── Landing (SEO) cloud routine (token-authed, NOT staff session) ──
    path(
        "manteniment-routine/brief/",
        manteniment_routine.brief,
        name="manteniment_routine_brief",
    ),
    path(
        "manteniment-routine/video/",
        manteniment_routine.video,
        name="manteniment_routine_video",
    ),
    path(
        "manteniment-routine/part/",
        manteniment_routine.part,
        name="manteniment_routine_part",
    ),
    path(
        "landing-routine/brief/",
        landing_routine.brief,
        name="landing_routine_brief",
    ),
    path(
        "landing-routine/prosa/",
        landing_routine.prosa,
        name="landing_routine_prosa",
    ),
    # Authenticated user area
    path("compte/dashboard/", compte_views.dashboard, name="compte_dashboard"),
    path("compte/perfil/", compte_views.perfil, name="compte_perfil"),
    path("reclama/", compte_views.reclama_info, name="reclama_info"),
    path("compte/reclama/", compte_views.reclama_aplicar, name="compte_reclama"),
    path(
        "compte/propostes/",
        compte_views.proposta_crear,
        name="compte_proposta_crear",
    ),
    path(
        "compte/solicituds/",
        compte_views.solicitud_crear,
        name="compte_solicitud_crear",
    ),
    # Manager self-service: GET snapshot + PATCH non-critical fields.
    # Permission: requires UserArtista(usuari, artista, verificat=True).
    path(
        "compte/artista/<int:pk>/editar/",
        compte_views.gestor_artista_editar,
        name="compte_gestor_artista_editar",
    ),
    # Sprint Portal Artista Ampliat (2026-05-20): slug-based surface.
    # Same auth contract (`_gestor_check`) but resolved by slug.
    path(
        "compte/artista/<slug:slug>/qualitat/",
        compte_views.gestor_artista.qualitat,
        name="compte_gestor_artista_qualitat",
    ),
    path(
        "compte/artista/<slug:slug>/editar/",
        compte_views.gestor_artista.editar,
        name="compte_gestor_artista_editar_slug",
    ),
    path(
        "compte/artista/<slug:slug>/deezer-ids/",
        compte_views.gestor_artista.deezer_id_add,
        name="compte_gestor_artista_deezer_add",
    ),
    path(
        "compte/artista/<slug:slug>/deezer-ids/<int:dz_id>/",
        compte_views.gestor_artista.deezer_id_delete,
        name="compte_gestor_artista_deezer_delete",
    ),
    path(
        "compte/artista/<slug:slug>/localitats/",
        compte_views.gestor_artista.localitat_add,
        name="compte_gestor_artista_localitat_add",
    ),
    path(
        "compte/artista/<slug:slug>/localitats/<int:loc_id>/",
        compte_views.gestor_artista.localitat_delete,
        name="compte_gestor_artista_localitat_delete",
    ),
    path(
        "compte/artista/<slug:slug>/cancons-pendents/",
        compte_views.gestor_artista.cancons_pendents,
        name="compte_gestor_artista_cancons_pendents",
    ),
    path(
        "compte/artista/<slug:slug>/cancons-pendents/ping-staff/",
        compte_views.gestor_artista.cancons_pendents_ping_staff,
        name="compte_gestor_artista_cancons_pendents_ping_staff",
    ),
    path(
        "compte/artista/<slug:slug>/sollicituds/",
        compte_views.gestor_artista.sollicituds_gestor,
        name="compte_gestor_artista_sollicituds",
    ),
    # Public feedback (authenticated, any user)
    path("feedback/", compte_views.feedback_crear, name="feedback_crear"),
    # Account deletion (self-service): request sends a confirmation email.
    path(
        "compte/esborrar-sollicitud/",
        compte_views.compte_esborrar_sollicitar,
        name="compte_esborrar_sollicitar",
    ),
    # ── Sprint J — RGPD ──
    path(
        "compte/exportar-dades/",
        compte_views.exportar_dades,
        name="compte_exportar_dades",
    ),
    path(
        "compte/baixa-newsletter/",
        compte_views.baixa_newsletter,
        name="compte_baixa_newsletter",
    ),
    path(
        "compte/baixa-avis-top/",
        compte_views.baixa_avis_top,
        name="compte_baixa_avis_top",
    ),
    # ── Staff (is_staff required) ──
    path("staff/dashboard/", staff_views.dashboard, name="staff_dashboard"),
    # One-click «Aprovar» / «Rebutjar» from the daily mail: signed token +
    # staff session, plain Django view (renders a page, not JSON).
    path(
        "staff/correu/canco/<int:pk>/<str:accio>/<str:token>/",
        staff_correu.canco_accio,
        name="staff_correu_canco_accio",
    ),
    path(
        "staff/correu/sollicitud/<int:pk>/aprovar/<str:token>/",
        staff_correu.sollicitud_aprovar,
        name="staff_correu_sollicitud_aprovar",
    ),
    path("staff/estat/", staff_views.estat, name="staff_estat"),
    # K1: ethical aggregate analytics dashboard.
    path(
        "staff/analytics/summary/",
        staff_views.analytics_summary,
        name="staff_analytics_summary",
    ),
    path(
        "staff/analytics/seo/",
        staff_views.analytics_seo,
        name="staff_analytics_seo",
    ),
    # GoAccess Caddy-log report — proxied behind IsStaff. The file
    # itself lives outside Django's static dirs precisely so it
    # can't leak via Caddy's file_server.
    path(
        "staff/analytics/goaccess/",
        staff_views.goaccess_report,
        name="staff_goaccess_report",
    ),
    # Pendents
    path("staff/pendents/", staff_views.pendents_list, name="staff_pendents_list"),
    path(
        "staff/pendents/<int:pk>/aprovar/",
        staff_views.pendent_aprovar,
        name="staff_pendent_aprovar",
    ),
    path(
        "staff/pendents/<int:pk>/descartar/",
        staff_views.pendent_descartar,
        name="staff_pendent_descartar",
    ),
    # Artistes
    path("staff/artistes/", staff_views.artistes_list, name="staff_artistes_list"),
    path("staff/segells/", staff_views.segells_list, name="staff_segells"),
    path("staff/avui/", staff_views.avui, name="staff_avui"),
    path(
        "staff/videos-dubtosos/",
        staff_views.videos_dubtosos_list,
        name="staff_videos_dubtosos",
    ),
    path(
        "staff/videos-dubtosos/assignar/",
        staff_views.video_dubtos_assignar,
        name="staff_video_dubtos_assignar",
    ),
    path(
        "staff/cancons/<int:pk>/preview/",
        staff_views.canco_preview,
        name="staff_canco_preview",
    ),
    path(
        "staff/rebutjos-automatics/",
        staff_views.rebutjos_auto_list,
        name="staff_rebutjos_auto",
    ),
    path(
        "staff/rebutjos-automatics/<int:pk>/desfer/",
        staff_views.rebuig_auto_desfer,
        name="staff_rebuig_auto_desfer",
    ),
    path(
        "staff/artistes/afins/",
        staff_views.artistes_afins,
        name="staff_artistes_afins",
    ),
    path("staff/index/", staff_views.index_mensual, name="staff_index_mensual"),
    path(
        "staff/avisos-top/enviar/",
        staff_views.avisos_top_enviar,
        name="staff_avisos_top_enviar",
    ),
    path(
        "staff/artistes/fusionar/",
        staff_views.artistes_fusionar,
        name="staff_artistes_fusionar",
    ),
    path(
        "staff/artistes/search/",
        staff_views.artistes_search,
        name="staff_artistes_search",
    ),
    path(
        "staff/artistes/crear/",
        staff_views.artista_crear,
        name="staff_artista_crear",
    ),
    path(
        "staff/artistes/<int:pk>/",
        staff_views.artista_detail,
        name="staff_artista_detail",
    ),
    path(
        "staff/artistes/<int:pk>/mb-clear/",
        staff_views.artista_mb_clear,
        name="staff_artista_mb_clear",
    ),
    path(
        "staff/artistes/<int:pk>/lastfm-clear/",
        staff_views.artista_lastfm_clear,
        name="staff_artista_lastfm_clear",
    ),
    path(
        "staff/artistes/<int:pk>/sync-mb/",
        staff_views.artista_sync_mb,
        name="staff_artista_sync_mb",
    ),
    # Cançons
    path("staff/cancons/", staff_views.cancons_list, name="staff_cancons_list"),
    path("staff/cancons/accio/", staff_views.cancons_accio, name="staff_cancons_accio"),
    path(
        "staff/cancons/<int:pk>/",
        staff_views.canco_detail,
        name="staff_canco_detail",
    ),
    path(
        "staff/cancons/<int:pk>/top/",
        staff_views.canco_top_breakdown,
        name="staff_canco_top_breakdown",
    ),
    # Legacy alias — kept alive for any in-flight SPA bundle. Same view
    # at both URLs (cleaner than 301 because the staff endpoints support
    # POST/PATCH where 301 → method downgrade is unsafe).
    path(
        "staff/cancons/<int:pk>/ranking/",
        staff_views.canco_top_breakdown,
        name="staff_canco_ranking_breakdown",
    ),
    # Albums
    path("staff/albums/", staff_views.albums_list, name="staff_albums_list"),
    path(
        "staff/albums/<int:pk>/",
        staff_views.album_detail,
        name="staff_album_detail",
    ),
    # Top provisional (canonical) + legacy ranking aliases.
    path("staff/top/", staff_views.top_list, name="staff_top_list"),
    path("staff/top/accio/", staff_views.top_accio, name="staff_top_accio"),
    # Legacy aliases (POST-safe — same view, no redirect).
    path("staff/ranking/", staff_views.top_list, name="staff_ranking_list"),
    path("staff/ranking/accio/", staff_views.top_accio, name="staff_ranking_accio"),
    # Propostes
    path("staff/propostes/", staff_views.propostes_list, name="staff_propostes_list"),
    path(
        "staff/propostes/<int:pk>/",
        staff_views.proposta_detail,
        name="staff_proposta_detail",
    ),
    path(
        "staff/propostes/<int:pk>/aprovar/",
        staff_views.proposta_aprovar,
        name="staff_proposta_aprovar",
    ),
    path(
        "staff/propostes/<int:pk>/fusionar/",
        staff_views.proposta_fusionar,
        name="staff_proposta_fusionar",
    ),
    path(
        "staff/propostes/<int:pk>/rebutjar/",
        staff_views.proposta_rebutjar,
        name="staff_proposta_rebutjar",
    ),
    # Sol·licituds de gestió
    path(
        "staff/solicituds/", staff_views.solicituds_list, name="staff_solicituds_list"
    ),
    path(
        "staff/solicituds/<int:pk>/toggle/",
        staff_views.solicitud_toggle,
        name="staff_solicitud_toggle",
    ),
    path(
        "staff/solicituds/<int:pk>/rebutjar/",
        staff_views.solicitud_rebutjar,
        name="staff_solicitud_rebutjar",
    ),
    # Sprint Workflow Sol·licituds de revisió (2026-05-20)
    path(
        "staff/sollicituds-revisio/",
        staff_sr.llistar,
        name="staff_sollicituds_revisio_list",
    ),
    path(
        "staff/sollicituds-revisio/<int:pk>/",
        staff_sr.detall,
        name="staff_sollicituds_revisio_detall",
    ),
    path(
        "staff/sollicituds-revisio/<int:pk>/marcar-en-revisio/",
        staff_sr.marcar_en_revisio,
        name="staff_sollicituds_revisio_marcar_en_revisio",
    ),
    path(
        "staff/sollicituds-revisio/<int:pk>/reconsiderar-rebutjada/",
        staff_sr.reconsiderar_rebutjada,
        name="staff_sollicituds_revisio_reconsiderar_rebutjada",
    ),
    path(
        "staff/sollicituds-revisio/<int:pk>/resoldre/",
        staff_sr.resoldre,
        name="staff_sollicituds_revisio_resoldre",
    ),
    path(
        "staff/sollicituds-revisio/<int:pk>/aprovar-totes/",
        staff_sr.aprovar_totes,
        name="staff_sollicituds_revisio_aprovar_totes",
    ),
    path(
        "staff/usuaris/<int:pk>/conversa/",
        staff_conversa.conversa,
        name="staff_usuari_conversa",
    ),
    # Historial
    path("staff/historial/", staff_views.historial_list, name="staff_historial_list"),
    # Configuració
    path("staff/configuracio/", staff_views.configuracio, name="staff_configuracio"),
    # Auditoria
    path("staff/auditlog/", staff_views.auditlog, name="staff_auditlog"),
    # ── Sprint I — public PNG endpoint Meta can fetch from ──
    # See web/api/social_public.py for the rationale. NB: no trailing
    # slash — Meta's image fetcher dislikes URLs that end in a slash
    # right after the .png extension.
    path(
        "social/render/<str:filename>",
        social_public.render_public,
        name="social_render_public",
    ),
    # ── Newsletter review draft (opt-out flow) ──
    path(
        "staff/newsletter/esborrany/",
        staff_views.newsletter_esborrany,
        name="staff_newsletter_esborrany",
    ),
    path(
        "staff/newsletter/esborrany/cancellar/",
        staff_views.newsletter_esborrany_cancellar,
        name="staff_newsletter_esborrany_cancellar",
    ),
    path(
        "staff/newsletter/esborrany/preview/",
        staff_views.newsletter_esborrany_preview,
        name="staff_newsletter_esborrany_preview",
    ),
    path(
        "staff/newsletter/esborrany/generar/",
        staff_views.newsletter_esborrany_generar,
        name="staff_newsletter_esborrany_generar",
    ),
    path(
        "staff/newsletter/esborrany/publicar-comunitat/",
        staff_views.newsletter_esborrany_publicar_comunitat,
        name="staff_newsletter_esborrany_publicar_comunitat",
    ),
    path(
        "staff/newsletter/setmanes/",
        staff_views.newsletter_setmanes,
        name="staff_newsletter_setmanes",
    ),
    # ── Sprint I — social distribution (staff) ──
    path("staff/social/", staff_views.social_list, name="staff_social_list"),
    path(
        "staff/social/metrics-summary/",
        staff_views.social_metrics_summary,
        name="staff_social_metrics_summary",
    ),
    path(
        "staff/social/estat-canals/",
        staff_views.social_estat_canals,
        name="staff_social_estat_canals",
    ),
    path(
        "staff/social/preview/", staff_views.social_preview, name="staff_social_preview"
    ),
    path(
        "staff/social/preview-all/",
        staff_views.social_preview_all,
        name="staff_social_preview_all",
    ),
    path(
        "staff/social/publicar-ara/",
        staff_views.social_publicar_ara,
        name="staff_social_publicar_ara",
    ),
    path(
        "staff/social/reset/",
        staff_views.social_reset,
        name="staff_social_reset",
    ),
    path(
        "staff/social/eliminar-instagram/",
        staff_views.social_eliminar_instagram,
        name="staff_social_eliminar_instagram",
    ),
    path(
        "staff/social/eliminar-remot/",
        staff_views.social_eliminar_remot,
        name="staff_social_eliminar_remot",
    ),
    path(
        "staff/social/republicar/",
        staff_views.social_republicar,
        name="staff_social_republicar",
    ),
    path("staff/social/toggle/", staff_views.social_toggle, name="staff_social_toggle"),
    path(
        "staff/social/invitacions/",
        staff_views.social_invitacions,
        name="staff_social_invitacions",
    ),
    path(
        "staff/social/invitacions/acceptar/",
        staff_views.social_invitacio_acceptar,
        name="staff_social_invitacio_acceptar",
    ),
    path(
        "staff/social/matriu/",
        staff_views.social_matriu,
        name="staff_social_matriu",
    ),
    path(
        "staff/social/matriu/toggle/",
        staff_views.social_matriu_toggle,
        name="staff_social_matriu_toggle",
    ),
    path(
        "staff/social/delay/",
        staff_views.social_delay,
        name="staff_social_delay",
    ),
    path(
        "staff/social/credentials/",
        staff_views.social_credentials_save,
        name="staff_social_credentials_save",
    ),
    path(
        "staff/social/credentials/test/",
        staff_views.social_credentials_test,
        name="staff_social_credentials_test",
    ),
    path(
        "staff/social/credentials/clear/",
        staff_views.social_credentials_clear,
        name="staff_social_credentials_clear",
    ),
    # Mastodon
    path(
        "staff/social/mastodon/",
        staff_views.social_mastodon_save,
        name="staff_social_mastodon_save",
    ),
    path(
        "staff/social/mastodon/test/",
        staff_views.social_mastodon_test,
        name="staff_social_mastodon_test",
    ),
    path(
        "staff/social/mastodon/clear/",
        staff_views.social_mastodon_clear,
        name="staff_social_mastodon_clear",
    ),
    # Bluesky
    path(
        "staff/social/bluesky/",
        staff_views.social_bluesky_save,
        name="staff_social_bluesky_save",
    ),
    path(
        "staff/social/bluesky/test/",
        staff_views.social_bluesky_test,
        name="staff_social_bluesky_test",
    ),
    path(
        "staff/social/bluesky/clear/",
        staff_views.social_bluesky_clear,
        name="staff_social_bluesky_clear",
    ),
    # Telegram
    path(
        "staff/social/telegram/",
        staff_views.social_telegram_save,
        name="staff_social_telegram_save",
    ),
    path(
        "staff/social/telegram/test/",
        staff_views.social_telegram_test,
        name="staff_social_telegram_test",
    ),
    path(
        "staff/social/telegram/clear/",
        staff_views.social_telegram_clear,
        name="staff_social_telegram_clear",
    ),
    # Spotify (FASE B of the playlists revival sprint).
    # `estat/` is GET, the others are POST. The OAuth `callback/` is
    # NOT the redirect URL Spotify hits — that's the SPA route
    # `/staff/social/spotify/callback`. Spotify never POSTs anywhere.
    path(
        "staff/social/spotify/estat/",
        staff_views.spotify_estat,
        name="staff_social_spotify_estat",
    ),
    path(
        "staff/social/spotify/oauth-start/",
        staff_views.spotify_oauth_start,
        name="staff_social_spotify_oauth_start",
    ),
    path(
        "staff/social/spotify/oauth-callback/",
        staff_views.spotify_oauth_callback,
        name="staff_social_spotify_oauth_callback",
    ),
    path(
        "staff/social/spotify/sync/",
        staff_views.spotify_sync,
        name="staff_social_spotify_sync",
    ),
    path(
        "staff/social/slides/",
        staff_views.social_slides_for,
        name="staff_social_slides_for",
    ),
    path(
        "staff/social/render/<str:filename>/",
        staff_views.social_render_serve,
        name="staff_social_render_serve",
    ),
    # Feedback (user-filed corrections)
    path(
        "staff/feedback/",
        staff_views.feedback_list,
        name="staff_feedback_list",
    ),
    path(
        "staff/feedback/<int:pk>/resolve/",
        staff_views.feedback_resolve,
        name="staff_feedback_resolve",
    ),
    # Usuaris
    path("staff/usuaris/", staff_views.usuaris_list, name="staff_usuaris_list"),
    path(
        "staff/usuaris/<int:pk>/",
        staff_views.usuari_detail,
        name="staff_usuari_detail",
    ),
    path(
        "staff/usuaris/<int:pk>/toggle-actiu/",
        staff_views.usuari_toggle_actiu,
        name="staff_usuari_toggle_actiu",
    ),
    path(
        "staff/usuaris/<int:pk>/reset-2fa/",
        staff_views.usuari_reset_2fa,
        name="staff_usuari_reset_2fa",
    ),
    path(
        "staff/usuaris/<int:pk>/enviar-reset-password/",
        staff_views.usuari_enviar_reset_password,
        name="staff_usuari_enviar_reset_password",
    ),
    path(
        "staff/usuaris/<int:pk>/reenviar-verificacio/",
        staff_views.usuari_reenviar_verificacio,
        name="staff_usuari_reenviar_verificacio",
    ),
    path(
        "staff/usuaris/<int:pk>/esborrar/",
        staff_views.usuari_esborrar,
        name="staff_usuari_esborrar",
    ),
    # ── HomePage feed (Sprint I) ──
    path("stats/", home_views.stats, name="home_stats"),
    # Sprint I bis: replaced "nova de la setmana" with "destacada
    # (most-climbed)" semantics. URL renamed; no legacy alias kept
    # because the SPA bundle is rebuilt in lockstep.
    path(
        "top/canco-destacada/",
        home_views.top_canco_destacada,
        name="home_canco_destacada",
    ),
    path(
        "artistes/destacat/",
        home_views.artista_destacat,
        name="home_artista_destacat",
    ),
    path(
        "artistes/descoberta/",
        home_views.artistes_descoberta,
        name="home_artistes_descoberta",
    ),
    # Albums list (Sprint I) — placed before any /albums/<slug>/ to keep
    # the URL resolver from misinterpreting "list" as a slug.
    path("albums/", album_views.album_list, name="album_list"),
    # Ranking (top 40 per territory + week)
    path("top/", top_views.ranking, name="top"),
    # Legacy public path → permanent redirect to the canonical /api/v1/top/.
    # GET-only endpoint, so 301 with query-string preservation is safe.
    path(
        "ranking/",
        RedirectView.as_view(pattern_name="api:top", permanent=True, query_string=True),
        name="ranking",
    ),
    # Artistes
    path("artistes/", artistes_views.artistes_list, name="artistes_list"),
    path("artistes/<slug:slug>/", artistes_views.artista_detail, name="artista_detail"),
    path(
        "artistes/<slug:slug>/any/<int:year>/",
        artistes_views.artista_any,
        name="artista_any",
    ),
    path(
        "artistes/<slug:slug>/any/<int:year>/imatge/<int:n>.jpg",
        artistes_views.artista_any_imatge,
        name="artista_any_imatge",
    ),
    path(
        "segells/<slug:slug>/any/<int:year>/",
        artistes_views.segell_any,
        name="segell_any",
    ),
    # Albums
    path("albums/<slug:slug>/", album_views.album_detail, name="album_detail"),
    # Cançons
    path("cancons/<slug:slug>/", canco_views.canco_detail, name="canco_detail"),
    path(
        "cancons/<slug:slug>/top-breakdown/",
        canco_views.canco_top_breakdown,
        name="canco_top_breakdown_public",
    ),
    # Mapa (existing + drill-down)
    path("mapa/artistes/", mapa_views.mapa_artistes, name="mapa_artistes"),
    path("mapa/stats/", mapa_views.mapa_stats, name="mapa_stats"),
    path(
        "mapa/municipi-artistes/",
        mapa_views.mapa_municipi_artistes,
        name="mapa_municipi_artistes",
    ),
    path(
        "mapa/artistes-top/",
        mapa_views.mapa_artistes_top,
        name="mapa_artistes_top",
    ),
    # Location API — reference data, no auth required
    path("localitzacio/territoris/", mapa_views.api_territoris, name="api_territoris"),
    path("localitzacio/comarques/", mapa_views.api_comarques, name="api_comarques"),
    path("localitzacio/municipis/", mapa_views.api_municipis, name="api_municipis"),
    path(
        "localitzacio/municipi-lookup/",
        mapa_views.api_municipi_lookup,
        name="api_municipi_lookup",
    ),
    # Image upload (publication editor + profile photo)
    path("upload/imatge/", comunitat_views.upload_imatge, name="upload_imatge"),
    # Missatgeria interna
    path(
        "missatges/",
        comunitat_views.missatges_inbox,
        name="missatges_inbox",
    ),
    path(
        "missatges/nou/",
        comunitat_views.missatge_crear,
        name="missatge_crear",
    ),
    path(
        "missatges/amb/<int:altre_pk>/",
        comunitat_views.missatges_amb_usuari,
        name="missatges_amb_usuari",
    ),
    # Comentaris a publicacions
    path(
        "comunitat/publicacions/<int:pk>/comentaris/",
        comunitat_views.publicacio_comentaris,
        name="publicacio_comentaris",
    ),
    path(
        "comunitat/comentaris/<int:pk>/",
        comunitat_views.comentari_esborrar,
        name="comentari_esborrar",
    ),
    # ── Grup C · Community platform ──
    # User profile (own, authenticated)
    path(
        "compte/perfil-usuari/",
        comunitat_views.perfil_usuari,
        name="compte_perfil_usuari",
    ),
    # Directori (registered users only)
    path("comunitat/directori/", comunitat_views.directori, name="comunitat_directori"),
    # Publicacions feed (authenticated view) + public-only feed
    path(
        "comunitat/publicacions/",
        comunitat_views.publicacions,
        name="comunitat_publicacions",
    ),
    path(
        "comunitat/publicacions/<int:pk>/",
        comunitat_views.publicacio_detail,
        name="comunitat_publicacio_detail",
    ),
    path(
        "comunitat/publicacions-publiques/",
        comunitat_views.publicacions_publiques,
        name="comunitat_publicacions_publiques",
    ),
    # Staff moderation surfaces
    path(
        "staff/publicacions/",
        comunitat_views.staff_publicacions,
        name="staff_publicacions",
    ),
    path(
        "staff/publicacions/<int:pk>/decidir/",
        comunitat_views.staff_publicacio_decidir,
        name="staff_publicacio_decidir",
    ),
    path(
        "staff/directori-usuaris/",
        comunitat_views.staff_directori_usuaris,
        name="staff_directori_usuaris",
    ),
    path(
        "staff/directori-usuaris/<int:usuari_id>/toggle/",
        comunitat_views.staff_directori_toggle_visible,
        name="staff_directori_toggle_visible",
    ),
    # Community safety (Slice A)
    path("comunitat/bloquejar/", comunitat_views.bloquejar, name="comunitat_bloquejar"),
    path(
        "comunitat/desbloquejar/",
        comunitat_views.desbloquejar,
        name="comunitat_desbloquejar",
    ),
    path("comunitat/denunciar/", comunitat_views.denunciar, name="comunitat_denunciar"),
    path("staff/denuncies/", comunitat_views.staff_denuncies, name="staff_denuncies"),
    path(
        "staff/denuncies/<int:pk>/resoldre/",
        comunitat_views.staff_denuncia_resoldre,
        name="staff_denuncia_resoldre",
    ),
]
