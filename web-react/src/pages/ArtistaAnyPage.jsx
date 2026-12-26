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
import { deezerImg } from '../lib/img'
import { useAuth } from '../context/AuthContext'
import useApi from '../hooks/useApi'
import TaulaCancons from '../components/rd/TaulaCancons'
import { Band, Glow, Glass, Kicker, Crit, Numeral, RdCover } from '../components/rd/primitives'
import { terr, terrAccent, shade } from '../components/rd/terr'

function Kpi({ n, label }) {
  return (
    <span className="rd-cc-pos rd-glass">
      <Numeral n={n} size={24} color="var(--color-tq-yellow)" />
      <em>{label}</em>
    </span>
  )
}

const nf = new Intl.NumberFormat('ca')
const ordinal = (n) => `${n}${{ 1: 'r', 2: 'n', 3: 'r', 4: 't' }[n] || 'è'}`
const dataCurta = (iso) => {
  const [, m, d] = iso.split('-')
  return `${Number(d)}/${Number(m)}`
}

function Fet({ n, children }) {
  return (
    <li className="flex items-baseline gap-3">
      <Numeral n={n} size={22} color="var(--color-tq-yellow)" />
      <span className="text-sm text-white/80">{children}</span>
    </li>
  )
}

/* One colour per album (legend order = weeks on top). Series colours
   borrow the territory accents — the only categorical palette we have;
   past five albums the rest share grey. */
const SERIES = ['var(--color-tq-yellow)', ...['BAL', 'CNO', 'CAT', 'AND'].map(terrAccent)]
const ALTRES = 'rgba(255,255,255,0.45)'
const colAlbum = i => (i != null && i < SERIES.length ? SERIES[i] : ALTRES)

function Llegenda({ albums }) {
  if (!albums?.length) return null
  return (
    <ul className="flex flex-wrap gap-x-4 gap-y-1 mt-3 text-xs text-white/75">
      {albums.slice(0, SERIES.length).map((a, i) => (
        <li key={a.slug} className="flex items-center gap-1.5">
          <span aria-hidden="true" style={{ width: 9, height: 9, borderRadius: 9, background: colAlbum(i) }} />
          <Link to={`/album/${a.slug}`} className="hover:underline">{a.nom}</Link>
        </li>
      ))}
      {albums.length > SERIES.length && (
        <li className="flex items-center gap-1.5">
          <span aria-hidden="true" style={{ width: 9, height: 9, borderRadius: 9, background: ALTRES }} />altres
        </li>
      )}
    </ul>
  )
}

/* Weeks on the chart per month, stacked by the album that led each week. */
function Mesos({ mesos, linia }) {
  const max = Math.max(1, ...mesos.map(m => m.setmanes))
  return (
    <div className="flex items-end gap-1.5 mt-4" style={{ height: 120 }} role="img"
      aria-label={mesos.filter(m => m.setmanes).map(m => `${m.mes}: ${m.setmanes} setmanes`).join(', ')}>
      {mesos.map((m, mi) => {
        const del = linia.filter(p => +p.setmana.slice(5, 7) === mi + 1).map(p => p.album)
        const claus = [...new Set(del)].sort((x, y) => (x ?? 99) - (y ?? 99))
        return (
          <div key={m.mes} className="flex-1 flex flex-col items-center justify-end h-full" title={m.setmanes ? `${m.mes}: ${m.setmanes} setmanes, millor lloc ${m.millor_posicio}` : `${m.mes}: cap setmana`}>
            {m.setmanes > 0 && <span className="text-[10px] text-white/70 tabular-nums">{m.setmanes}</span>}
            <div className="flex flex-col-reverse overflow-hidden" style={{ width: '100%', height: `${(m.setmanes / max) * 80}%`, minHeight: m.setmanes ? 4 : 1, borderRadius: 4, background: 'rgba(255,255,255,0.12)' }}>
              {claus.map(k => (
                <div key={k ?? 'altres'} style={{ flex: del.filter(x => x === k).length, background: colAlbum(k) }} />
              ))}
            </div>
            <span className="text-[10px] uppercase tracking-wide text-white/45">{m.mes.slice(0, 3)}</span>
          </div>
        )
      })}
    </div>
  )
}

/* One line per song: how each one climbs and falls on the chosen top,
   week by week. Position 1 is the top edge; a week off the chart breaks
   the line. Colours cycle through the series palette. */
const LINIES = ['var(--color-tq-yellow)', ...['BAL', 'CNO', 'CAT', 'AND', 'VAL', 'ALG', 'FRA'].map(terrAccent)]
const colLinia = i => LINIES[i % LINIES.length]

function Evolucio({ evolucio }) {
  const [codi, setCodi] = useState(evolucio.tops[0].codi)
  const top = evolucio.tops.find(t => t.codi === codi) || evolucio.tops[0]
  const n = evolucio.setmanes.length
  const W = 600, H = 280, PX = 30, PY = 14, PB = 26
  // Month marks: the first charted-axis week of each month.
  const mesos = evolucio.setmanes.reduce((acc, d, i) => {
    const m = d.slice(0, 7)
    if (!acc.length || acc[acc.length - 1].m !== m) acc.push({ m, i })
    return acc
  }, [])
  const NOM_MES = ['gen', 'feb', 'març', 'abr', 'maig', 'juny', 'jul', 'ag', 'set', 'oct', 'nov', 'des']
  const x = i => PX + (n > 1 ? (i / (n - 1)) * (W - PX - 8) : (W - PX - 8) / 2)
  const y = p => PY + ((Math.min(p, 40) - 1) / 39) * (H - PY - PB)
  // Consecutive weeks join into one stroke; a gap starts a new one.
  const trams = punts => punts.reduce((acc, [i, p]) => {
    const darrer = acc[acc.length - 1]
    if (darrer && darrer[darrer.length - 1][0] === i - 1) darrer.push([i, p])
    else acc.push([[i, p]])
    return acc
  }, [])

  return (
    <>
      {evolucio.tops.length > 1 && (
        <div className="flex flex-wrap gap-2 mt-3" role="tablist" aria-label="Top">
          {evolucio.tops.map(t => (
            <button key={t.codi} type="button" role="tab" aria-selected={t.codi === top.codi} onClick={() => setCodi(t.codi)}
              className={`rd-pill${t.codi === top.codi ? ' rd-pill-on' : ''}`}
              style={t.codi === top.codi ? { background: 'var(--color-tq-yellow)', color: '#0a0a0a' } : undefined}>
              {terr(t.codi).short}
            </button>
          ))}
        </div>
      )}
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full mt-4" role="img"
        aria-label={`Posició de cada cançó al ${top.nom}, setmana a setmana: ${top.cancons.map(c => `«${c.nom}», ${c.punts.length} setmanes, millor lloc ${Math.min(...c.punts.map(p => p[1]))}`).join('; ')}`}>
        {mesos.map(({ m, i }, k) => {
          const fi = k + 1 < mesos.length ? mesos[k + 1].i : n - 1
          return (
            <g key={m}>
              {k % 2 === 1 && <rect x={x(i)} y={PY} width={Math.max(0, x(fi) - x(i))} height={H - PY - PB} fill="rgba(255,255,255,0.035)" />}
              <line x1={x(i)} x2={x(i)} y1={PY} y2={H - PB + 5} stroke="rgba(255,255,255,0.14)" strokeWidth="1" />
              {/* A month with a single week has no room for its name. */}
              {(k + 1 === mesos.length ? W - 8 - x(i) : x(fi) - x(i)) >= 30 && (
                <text x={x(i) + 4} y={H - 7} fontSize="12" fill="rgba(255,255,255,0.6)">{NOM_MES[+m.slice(5) - 1]}</text>
              )}
            </g>
          )
        })}
        {[1, 10, 20, 30, 40].map(p => (
          <g key={p}>
            <line x1={PX} x2={W - 8} y1={y(p)} y2={y(p)} stroke="rgba(255,255,255,0.10)" strokeWidth="1" />
            <text x={PX - 7} y={y(p) + 4} textAnchor="end" fontSize="12" fill="rgba(255,255,255,0.5)">{p}</text>
          </g>
        ))}
        {top.cancons.map((c, ci) => trams(c.punts).map((tr, ti) => (
          tr.length === 1
            ? <circle key={`${c.slug}-${ti}`} cx={x(tr[0][0])} cy={y(tr[0][1])} r="4" fill={colLinia(ci)}><title>{c.nom}</title></circle>
            : <polyline key={`${c.slug}-${ti}`} points={tr.map(([i, p]) => `${x(i)},${y(p)}`).join(' ')} fill="none" stroke={colLinia(ci)} strokeWidth="3" strokeLinejoin="round" strokeLinecap="round"><title>{c.nom}</title></polyline>
        )))}
      </svg>
      <ul className="flex flex-wrap gap-x-4 gap-y-1 mt-3 text-xs text-white/75">
        {top.cancons.map((c, ci) => (
          <li key={c.slug} className="flex items-center gap-1.5">
            <span aria-hidden="true" style={{ width: 9, height: 9, borderRadius: 9, background: colLinia(ci) }} />{c.nom}
          </li>
        ))}
      </ul>
    </>
  )
}

/* The two story cards (1080x1920), ready for Instagram. On a phone the
   button opens the system share sheet with the image; elsewhere it
   downloads it. */
function Targetes({ slug, any, nom }) {
  async function compartir(e, url, fitxer) {
    if (!navigator.canShare) return // plain link: the browser downloads it
    try {
      const blob = await (await fetch(url)).blob()
      const file = new File([blob], fitxer, { type: 'image/jpeg' })
      if (!navigator.canShare({ files: [file] })) return
      e.preventDefault()
      await navigator.share({ files: [file], title: `El ${any} de ${nom} als tops` })
    } catch { /* cancelled or unsupported: the link still works */ }
  }
  return (
    <div className="grid grid-cols-2 gap-4 mt-4">
      {[1, 2].map(n => {
        const url = `/api/v1/artistes/${slug}/any/${any}/imatge/${n}.jpg`
        const fitxer = `topquaranta-${any}-${slug}-${n}.jpg`
        return (
          <div key={n} className="flex flex-col gap-2">
            <img src={url} alt={n === 1 ? `Targeta amb les xifres de l'any de ${nom}` : `Targeta amb les gràfiques de l'any de ${nom}`}
              loading="lazy" style={{ width: '100%', aspectRatio: '9 / 16', borderRadius: 12, objectFit: 'cover' }} />
            <a href={url} download={fitxer} onClick={(e) => compartir(e, url, fitxer)}
              className="rd-btn rd-btn--ghost text-center" style={{ fontSize: 13, padding: '9px 12px' }}>
              {n === 1 ? 'Compartir les xifres' : 'Compartir les gràfiques'}
            </a>
          </div>
        )
      })}
    </div>
  )
}

/* Claim with the personal link and nothing else: an email (and the
   bio, if the page lacks one). No password — the link in the mail logs
   them in. */
function AltaAmbEnllac({ token, nom, demanaBio }) {
  const [email, setEmail] = useState('')
  const [bio, setBio] = useState('')
  const [ok, setOk] = useState(false)
  const [estat, setEstat] = useState(null) // null | 'busy' | 'fet'
  const [errors, setErrors] = useState({})

  async function envia(e) {
    e.preventDefault(); setEstat('busy'); setErrors({})
    try {
      await api.post('/auth/register/', { email, reclama: token, accepta_termes: ok, edat_min: ok, ...(bio.trim() ? { bio } : {}) })
      setEstat('fet')
    } catch (err) {
      setErrors(err.payload?.errors || { email: err.message || 'Error' })
      setEstat(null)
    }
  }

  if (estat === 'fet') {
    return (
      <p className="text-sm text-white/85" role="status">
        T'hem enviat un correu a <strong>{email}</strong>. Obre l'enllaç i ja ets dins com a gestor de {nom}: no cal contrasenya. Si no el veus, mira la brossa.
      </p>
    )
  }
  return (
    <form onSubmit={envia} className="flex flex-col gap-3">
      {demanaBio && (
        <label className="rd-fld">
          <span>Qui sou, en dues línies (opcional)</span>
          <textarea rows={3} maxLength={2000} value={bio} onChange={e => setBio(e.target.value)} />
        </label>
      )}
      <label className="rd-fld">
        <span>El teu correu</span>
        <input type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} required />
        {errors.email && <p className="rd-fld-err">{errors.email}</p>}
      </label>
      <label className="rd-consent">
        <input type="checkbox" checked={ok} onChange={e => setOk(e.target.checked)} required />
        <span>Tinc 14 anys o més i accepto els <a href="/legal/termes" target="_blank" rel="noopener" className="underline">termes</a> i la <a href="/legal/privacitat" target="_blank" rel="noopener" className="underline">privacitat</a>.</span>
      </label>
      {(errors.accepta_termes || errors.password2) && <p className="rd-fld-err">{errors.accepta_termes || "L'enllaç ha caducat: demana'ns-en un de nou."}</p>}
      <button type="submit" disabled={estat === 'busy'} className="rd-btn rd-btn--hot" style={{ justifyContent: 'center' }}>
        {estat === 'busy' ? 'Un moment…' : `Soc ${nom}: gestionar el perfil`}
      </button>
      <p className="text-[11px] text-white/55">Sense contrasenya: t'enviem un enllaç per entrar.</p>
    </form>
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
  } else if (token) {
    cta = (
      <>
        <AltaAmbEnllac token={token} nom={a.nom} demanaBio={data.falta.includes('la biografia')} />
        <p className="text-xs text-white/55 mt-3">Ja tens compte? <Link to={`/compte/accedir?reclama=${encodeURIComponent(token)}`} className="underline">Entra</Link>.</p>
      </>
    )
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
                {r.ratxa.setmanes > 1 && <Kpi n={r.ratxa.setmanes} label="setmanes seguides" />}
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
              {/* On a phone the claim card is at the very bottom: whoever comes
                  with the personal link gets the way there up front. */}
              {token && !isManager && claim !== 'pendent' && (
                <a href="#reclama" className="rd-btn rd-btn--hot" style={{ fontSize: 13, padding: '9px 16px' }}>Soc {a.nom}: gestionar el perfil</a>
              )}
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
                <Kicker color="var(--color-tq-yellow)">l'any en xifres</Kicker>
                <Crit as="h2" className="rd-cc-h2">EL RESUM</Crit>
                <ul className="flex flex-col gap-2 mt-3">
                  <Fet n={r.setmanes}>{r.setmanes === 1 ? 'setmana' : 'setmanes'} en algun top, des de la del {dataCurta(r.primera_setmana)} amb «{r.primera_canco}»</Fet>
                  {r.ratxa.setmanes > 1 && (
                    <Fet n={r.ratxa.setmanes}>setmanes seguides sense sortir-ne, del {dataCurta(r.ratxa.inici)} al {dataCurta(r.ratxa.final)}</Fet>
                  )}
                  {r.top10 > 0 && <Fet n={r.top10}>{r.top10 === 1 ? 'setmana' : 'setmanes'} entre els deu primers</Fet>}
                  {r.visualitzacions > 0 && <Fet n={nf.format(r.visualitzacions)}>visualitzacions a YouTube durant les setmanes al top</Fet>}
                  {r.entre_artistes.de > 1 && (
                    <Fet n={ordinal(r.entre_artistes.lloc)}>artista amb més setmanes als tops, d'entre {r.entre_artistes.de}</Fet>
                  )}
                </ul>
              </Glass>
            )}

            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">per a les històries</Kicker>
                <Crit as="h2" className="rd-cc-h2">COMPARTEIX-HO</Crit>
                <p className="text-xs text-white/55 mt-2">Dues imatges a mida d'història d'Instagram. Si ens hi esmentes (@topquaranta), ho compartim.</p>
                <Targetes slug={a.slug} any={data.any} nom={a.nom} />
              </Glass>
            )}

            {r && r.evolucio.setmanes.length > 1 && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">setmana a setmana</Kicker>
                <Crit as="h2" className="rd-cc-h2">L'EVOLUCIÓ</Crit>
                <p className="text-xs text-white/55 mt-2">Una línia per cançó: com puja i baixa cada setmana. A dalt de tot, el número 1.</p>
                <Evolucio evolucio={r.evolucio} />
              </Glass>
            )}

            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">mes a mes</Kicker>
                <Crit as="h2" className="rd-cc-h2">ELS MESOS</Crit>
                <p className="text-xs text-white/55 mt-2">Setmanes al top cada mes, amb el color de l'àlbum que hi era més amunt. El mes més fort: {r.mes_fort}.</p>
                <Mesos mesos={r.mesos} linia={r.linia} />
                <Llegenda albums={r.albums} />
              </Glass>
            )}

            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">les cançons de l'any</Kicker>
                <Crit as="h2" className="rd-cc-h2">AL TOP</Crit>
                <TaulaCancons cancons={r.llista_cancons} artistaSlug={a.slug} />
              </Glass>
            )}
          </div>

          <aside className="min-w-0 flex flex-col gap-4">
            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">on ha sonat</Kicker>
                <Crit as="h2" className="rd-cc-h2">TOP A TOP</Crit>
                <ul className="flex flex-col gap-2 mt-3">
                  {r.tops.map(t => (
                    <li key={t.top} className="flex items-baseline justify-between gap-3 text-sm">
                      <span className="text-white/85 first-letter:uppercase">{t.top}</span>
                      <span className="text-white/60 tabular-nums whitespace-nowrap">{t.setmanes} setm. · millor lloc {t.millor_posicio}</span>
                    </li>
                  ))}
                </ul>
              </Glass>
            )}
            <Glass className="rd-cc-card" id="reclama" style={{ scrollMarginTop: 90 }}>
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
