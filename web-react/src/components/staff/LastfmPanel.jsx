/**
 * LastfmPanel — read-only display of Last.fm artist metadata.
 *
 * Mirrors the layout pattern of `MusicBrainzPanel`. The fields are
 * `Artista.lastfm_*`, frozen: Last.fm was retired in 2026-12 (ADR-0018)
 * and nothing syncs them any more. Still shown because the bio and tags
 * feed the public SEO fallback and genre, and staff may need to clear a
 * homonym's data.
 *
 * Bio HTML is embedded raw via `dangerouslySetInnerHTML`. Last.fm
 * already strips dangerous tags on its end and the field is only
 * visible to staff, so the risk surface is minimal.
 */
import { useState } from 'react'
import { api } from '../../lib/api'
import { Pill } from './StaffTable'

function Row({ label, value }) {
  if (value == null || value === '' || (Array.isArray(value) && value.length === 0)) {
    return null
  }
  const rendered = Array.isArray(value) ? value.join(', ') : value
  return (
    <div className="flex gap-3 text-sm border-b border-tq-ink/5 py-1.5 last:border-0">
      <span className="w-36 text-[11px] uppercase tracking-wide text-tq-ink/75 shrink-0">
        {label}
      </span>
      <span className="min-w-0 break-words">{rendered}</span>
    </div>
  )
}



export default function LastfmPanel({ data, onChange }) {
  const hasAnything =
    data?.bio_summary || (data?.tags || []).length > 0 || data?.image_large
  const [busy, setBusy] = useState(false)

  async function disconnect() {
    if (!confirm(
      'Esborrar les dades de Last.fm d\'aquest artista?\n\n' +
      'Això:\n' +
      '  • Esborra els tags, la bio i les imatges que tenim de Last.fm.\n' +
      '  • Re-infereix el gènere ignorant Last.fm (només MB-tags).\n\n' +
      "No es pot desfer: Last.fm ja no se sincronitza.\n\n" +
      "Útil quan les dades són d'un homònim " +
      "(p. ex. 'Fades' → 'The Fades' anglès)."
    )) return
    setBusy(true)
    try {
      await api.post(`/staff/artistes/${data.pk}/lastfm-clear/`, {
        disable_auto: true,
      })
      onChange?.()
    } catch (e) {
      alert(`Error: ${e.payload?.error || e.message}`)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="bg-white text-tq-ink rounded-lg border border-black/5 p-4">
      <div className="flex items-center justify-between gap-3 mb-3">
        <h2 className="font-semibold text-sm">Last.fm</h2>
        <div className="flex items-center gap-3">
          {!data?.auto_match_disabled && (
            <button
              type="button"
              onClick={disconnect}
              disabled={busy}
              className="text-[11px] px-2 py-1 rounded border border-rose-300 text-rose-700 hover:bg-rose-50 disabled:opacity-50"
              title="Desconnecta Last.fm si la coincidència és incorrecta"
            >
              Desconnectar
            </button>
          )}
        </div>
      </div>

      {data?.auto_match_disabled && (
        <p
          className="text-xs italic mb-2 p-2 rounded"
          style={{ background: 'rgba(239, 68, 68, 0.10)', color: 'var(--color-tq-danger)' }}
        >
          Dades de Last.fm <strong>esborrades</strong> per a aquest artista
          (col·lisió de nom amb un homònim).
        </p>
      )}

      {!hasAnything && !data?.auto_match_disabled && (
        <p className="text-xs text-tq-ink/75 italic mb-2">
          Aquest artista no té dades de Last.fm. Last.fm es va retirar el
          desembre de 2026 i ja no se'n sincronitza res.
        </p>
      )}

      {data?.image_large && (
        <img
          src={data.image_extralarge || data.image_large}
          alt=""
          className="w-32 h-32 object-cover rounded-md float-right ml-3 mb-3"
        />
      )}

      <Row
        label="Tags"
        value={(data?.tags || []).slice(0, 8).map(t => t.name).filter(Boolean)}
      />
      <Row
        label="Similars (rep.)"
        value={data?.nb_similars > 0 ? data.nb_similars : null}
      />

      {data?.bio_summary && (
        <details className="mt-3 text-xs text-tq-ink/80">
          <summary className="cursor-pointer font-semibold text-tq-ink/75 uppercase tracking-wide text-[11px]">
            Bio (resum)
          </summary>
          <div
            className="mt-2 prose prose-sm max-w-none"
            dangerouslySetInnerHTML={{ __html: data.bio_summary }}
          />
          {data.bio_content && data.bio_content !== data.bio_summary && (
            <details className="mt-2">
              <summary className="cursor-pointer font-semibold text-tq-ink/75 text-[11px]">
                veure bio sencera
              </summary>
              <div
                className="mt-2 prose prose-sm max-w-none"
                dangerouslySetInnerHTML={{ __html: data.bio_content }}
              />
            </details>
          )}
        </details>
      )}
    </div>
  )
}
