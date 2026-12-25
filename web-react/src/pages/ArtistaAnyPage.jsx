/**
 * ArtistaAnyPage — «El <any> de X als tops» (/any/<any>/<slug>).
 *
 * Public year summary of an artist, read from
 * /api/v1/artistes/<slug>/any/<any>/. Beta by design: it says what the
 * data covers and what the profile still lacks, and that list is the
 * reason for the claim CTA. With `?reclama=<token>` (the personal link
 * we send to the artist's Instagram) the CTA claims the profile in one
 * step instead of opening a request.
 */
import { useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { api } from '../lib/api'
import { cancoUrl } from '../lib/urls'
import { deezerImg } from '../lib/img'
import { useAuth } from '../context/AuthContext'
import useApi from '../hooks/useApi'
import { Band, Glow, Glass, Kicker, Crit, Numeral, RdCover } from '../components/rd/primitives'
import { terr, shade } from '../components/rd/terr'

function Kpi({ n, label }) {
  return (
    <span className="rd-cc-pos rd-glass">
      <Numeral n={n} size={24} color="var(--color-tq-yellow)" />
      <em>{label}</em>
    </span>
  )
}

export default function ArtistaAnyPage() {
  const { slug, any } = useParams()
  const [params] = useSearchParams()
  const token = params.get('reclama')
  const { profile, refresh } = useAuth()
  const { data, error, loading } = useApi(`/artistes/${slug}/any/${any}/`, {
    mapError: (e) => (e.status === 404 ? 'Artista no trobat.' : null),
  })
  const [claim, setClaim] = useState(null) // null | 'busy' | 'aprovat' | 'pendent' | 'error'

  if (loading) return <Band tone="top-hero"><div className="rd-cc-hero" style={{ minHeight: 220 }} /></Band>
  if (error || !data) {
    return (
      <Band tone="ink2">
        <Glass className="p-6 text-center max-w-xl mx-auto">
          <p className="text-white/80">{error || 'No disponible.'}</p>
          <Link to="/artistes" className="rd-btn rd-btn--hot mt-4 inline-block">← Torna al directori</Link>
        </Glass>
      </Band>
    )
  }

  const a = data.artista
  const r = data.resum
  const t = terr(a.territoris?.[0] || 'ALT')
  const isManager = profile?.verified_artist_pks?.includes(a.pk) || claim === 'aprovat'

  async function claimNow() {
    setClaim('busy')
    try {
      const res = await api.post('/compte/reclama/', { token })
      setClaim(res.estat === 'aprovat' ? 'aprovat' : 'pendent')
      if (refresh) refresh()
    } catch {
      setClaim('error')
    }
  }

  const registre = token
    ? `/compte/accedir?mode=registre&reclama=${encodeURIComponent(token)}`
    : `/compte/accedir?mode=registre&artista=${a.slug}`

  let cta
  if (isManager) {
    cta = <Link to={`/compte/artista/${a.pk}/editar`} className="rd-btn rd-btn--hot">Completar el perfil</Link>
  } else if (claim === 'pendent') {
    cta = <p className="text-sm text-white/80">Sol·licitud enviada. T'avisarem per correu quan estigui revisada.</p>
  } else if (profile && token) {
    cta = (
      <button type="button" onClick={claimNow} disabled={claim === 'busy'} className="rd-btn rd-btn--hot">
        {claim === 'busy' ? 'Un moment…' : `Soc ${a.nom}: gestionar el perfil`}
      </button>
    )
  } else if (profile) {
    cta = <Link to={`/compte/artista/gestio?artista=${a.slug}`} className="rd-btn rd-btn--hot">Ets {a.nom}? Reclama el perfil</Link>
  } else {
    cta = <Link to={registre} className="rd-btn rd-btn--hot">Ets {a.nom}? Reclama el perfil</Link>
  }

  return (
    <>
      <Band tone="top-hero">
        <Glow variant="a" color={t.deep} />
        <div className="rd-cc-hero">
          {a.imatge_url ? (
            <img src={deezerImg(a.imatge_url, 500)} alt="" className="rd-cc-tile" style={{ objectFit: 'cover' }} />
          ) : (
            <div className="rd-cc-tile" style={{ background: `linear-gradient(155deg, ${shade(t.deep, 0.14)} 0%, ${shade(t.deep, -0.28)} 100%)` }}>
              <span className="rd-cc-ini" style={{ color: t.accent }}>{(a.nom?.[0] || '?').toUpperCase()}</span>
            </div>
          )}
          <div className="min-w-0 flex-1">
            <Kicker color="var(--color-tq-yellow)">el {data.any} als tops · beta</Kicker>
            <Crit as="h1" className="rd-cc-title">{a.nom}</Crit>
            {r ? (
              <div className="rd-cc-badges">
                <Kpi n={r.setmanes} label={r.setmanes === 1 ? 'setmana al top' : 'setmanes al top'} />
                <Kpi n={`#${r.millor_posicio}`} label="millor posició" />
                <Kpi n={r.cancons} label={r.cancons === 1 ? 'cançó' : 'cançons'} />
                {r.numeros1 > 0 && <Kpi n={r.numeros1} label={r.numeros1 === 1 ? 'setmana al número 1' : 'setmanes al número 1'} />}
              </div>
            ) : (
              <p className="rd-cc-album">Encara no ha entrat a cap top el {data.any}.</p>
            )}
            {r && (
              <p className="rd-cc-album">
                Millor moment: «{r.millor_canco}», al lloc {r.millor_posicio} del {r.millor_top}.
              </p>
            )}
            <div className="flex flex-wrap gap-3 mt-3 items-center">
              <Link to={`/artista/${a.slug}`} className="rd-btn rd-btn--ghost" style={{ fontSize: 13, padding: '9px 16px' }}>Pàgina de l'artista</Link>
            </div>
          </div>
        </div>
      </Band>

      <Band tone="ink2">
        <div className="rd-cc-grid">
          <div className="min-w-0 flex flex-col gap-4">
            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">les cançons de l'any</Kicker>
                <Crit as="h2" className="rd-cc-h2">AL TOP</Crit>
                <ul className="flex flex-col gap-3 mt-3">
                  {r.llista_cancons.map(c => (
                    <li key={c.slug}>
                      <Link to={cancoUrl({ cancoSlug: c.slug, artistaSlug: a.slug, albumSlug: c.album_slug })} className="rd-trow">
                        <RdCover src={c.imatge_url ? deezerImg(c.imatge_url, 120) : null} label={c.nom} alt={c.nom} size={48} radius={8} />
                        <div className="min-w-0 flex-1">
                          <p className="rd-trow-title">{c.nom}</p>
                          <p className="rd-trow-artist">
                            Lloc {c.millor_posicio} del {c.millor_top} · {c.setmanes} {c.setmanes === 1 ? 'setmana' : 'setmanes'}
                          </p>
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
              </Glass>
            )}
          </div>

          <aside className="min-w-0 flex flex-col gap-4">
            <Glass className="rd-cc-card">
              <Kicker color="var(--color-tq-yellow)">en beta</Kicker>
              <Crit as="h2" className="rd-cc-h2">AIXÒ POT ESTAR MÉS COMPLET</Crit>
              {data.falta.length > 0 ? (
                <>
                  <p className="text-sm text-white/80 mt-3">A aquesta pàgina encara li falta:</p>
                  <ul className="list-disc pl-5 mt-2 text-sm text-white/80 flex flex-col gap-1">
                    {data.falta.map(f => <li key={f}>{f}</li>)}
                  </ul>
                </>
              ) : (
                <p className="text-sm text-white/80 mt-3">El perfil té totes les dades bàsiques.</p>
              )}
              {!isManager && (
                <p className="text-sm text-white/70 mt-3">
                  Si ets l'artista o el seu equip, registra't com a gestor i ajuda'ns a completar-la: confirmes les cançons, hi poses foto i biografia, i t'avisem cada vegada que entris a un top.
                </p>
              )}
              {claim === 'error' && <p className="text-sm mt-3" style={{ color: 'var(--color-tq-yellow)' }}>L'enllaç no és vàlid o ha caducat.</p>}
              <div className="mt-4">{cta}</div>
            </Glass>

            <Glass className="rd-cc-card">
              <Kicker color="var(--color-tq-yellow)">d'on surten les dades</Kicker>
              <ul className="list-disc pl-5 mt-2 text-xs text-white/60 flex flex-col gap-1">
                <li>Els tops de TopQuaranta van començar el 13 d'abril de 2026: abans no hi ha dades.</li>
                <li>Les posicions es calculen amb les visualitzacions setmanals a YouTube.</li>
                <li>Només hi compten les cançons en català publicades l'últim any.</li>
                <li>Si hi veus un error, digues-nos-ho: aquesta pàgina és nova.</li>
              </ul>
            </Glass>
          </aside>
        </div>
      </Band>
    </>
  )
}
