/**
 * SegellAnyPage — «El <any> de <segell> als tops» (/segell/<slug>/<any>).
 *
 * A record label's year on the charts, read from
 * /api/v1/segells/<slug>/any/<any>/: only songs from albums released
 * under it. Beta, like the artist page it links to; the CTA is a mail,
 * because a label gets its artists approved by hand, one by one.
 */
import { Link, useParams } from 'react-router-dom'
import { cancoUrl } from '../lib/urls'
import { deezerImg } from '../lib/img'
import useApi from '../hooks/useApi'
import { Band, Glow, Glass, Kicker, Crit, Numeral, RdCover } from '../components/rd/primitives'

const dataCurta = (iso) => {
  const [, m, d] = iso.split('-')
  return `${Number(d)}/${Number(m)}`
}

function Kpi({ n, label }) {
  return (
    <div className="rd-cc-badge">
      <Numeral n={n} size={24} color="var(--color-tq-yellow)" />
      <span className="text-xs text-white/70">{label}</span>
    </div>
  )
}

/* Songs on any chart each week: the taller the bar, the more songs. */
function Linia({ linia }) {
  const max = Math.max(1, ...linia.map(p => p.cancons))
  return (
    <div className="flex items-end gap-[3px] mt-4" style={{ height: 96 }} role="img"
      aria-label={`Cançons del segell al top cada setmana, de ${dataCurta(linia[0].setmana)} a ${dataCurta(linia[linia.length - 1].setmana)}`}>
      {linia.map(p => (
        <div key={p.setmana} title={`Setmana del ${dataCurta(p.setmana)}: ${p.cancons} ${p.cancons === 1 ? 'cançó' : 'cançons'}, millor lloc ${p.posicio}`}
          style={{ flex: 1, maxWidth: 18, height: `${(p.cancons / max) * 100}%`, minHeight: 3, borderRadius: 3, background: p.posicio === 1 ? 'var(--color-tq-yellow)' : 'rgba(255,255,255,0.45)' }} />
      ))}
    </div>
  )
}

export default function SegellAnyPage() {
  const { slug, any } = useParams()
  const { data, error, loading } = useApi(`/segells/${slug}/any/${any}/`, {
    mapError: (e) => (e.status === 404 ? 'Segell no trobat.' : null),
  })

  if (loading) return <Band tone="top-hero"><div className="rd-cc-hero" style={{ minHeight: 220 }} /></Band>
  if (error || !data) {
    return (
      <Band tone="ink2">
        <Glass className="p-6 text-center max-w-xl mx-auto">
          <p className="text-white/80">{error || 'No disponible.'}</p>
          <Link to="/top" className="rd-btn rd-btn--hot mt-4 inline-block">← Torna al top</Link>
        </Glass>
      </Band>
    )
  }

  const r = data.resum
  const assumpte = encodeURIComponent(`Som de ${data.nom}`)

  return (
    <>
      <Band tone="top-hero">
        <Glow variant="a" />
        <div className="rd-cc-hero">
          <div className="min-w-0 flex-1">
            <Kicker color="var(--color-tq-yellow)">el {data.any} als tops · segell · beta</Kicker>
            <Crit as="h1" className="rd-cc-title">{data.nom}</Crit>
            {r ? (
              <>
                <div className="rd-cc-badges">
                  <Kpi n={r.artistes} label={r.artistes === 1 ? 'artista al top' : 'artistes al top'} />
                  <Kpi n={r.cancons} label={r.cancons === 1 ? 'cançó' : 'cançons'} />
                  <Kpi n={r.setmanes} label={r.setmanes === 1 ? 'setmana amb presència' : 'setmanes amb presència'} />
                  <Kpi n={`#${r.millor_posicio}`} label="millor posició" />
                  {r.numeros1 > 0 && <Kpi n={r.numeros1} label={r.numeros1 === 1 ? 'setmana al número 1' : 'setmanes al número 1'} />}
                </div>
                <p className="rd-cc-album">
                  Millor moment: «{r.millor_canco}», de {r.millor_artista}, al lloc {r.millor_posicio} del {r.millor_top}.
                </p>
              </>
            ) : (
              <p className="rd-cc-album">Cap cançó d'aquest segell ha entrat a un top el {data.any}.</p>
            )}
          </div>
        </div>
      </Band>

      <Band tone="ink2">
        <div className="rd-cc-grid">
          <div className="min-w-0 flex flex-col gap-4">
            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">la casa</Kicker>
                <Crit as="h2" className="rd-cc-h2">ELS ARTISTES</Crit>
                <ul className="flex flex-col gap-3 mt-3">
                  {r.llista_artistes.map(a => (
                    <li key={a.slug}>
                      <Link to={`/any/${data.any}/${a.slug}`} className="rd-trow">
                        <RdCover src={a.imatge_url ? deezerImg(a.imatge_url, 120) : null} label={a.nom} alt={a.nom} size={48} radius={24} />
                        <div className="min-w-0 flex-1">
                          <p className="rd-trow-title">{a.nom}</p>
                          <p className="rd-trow-artist">
                            {a.setmanes} {a.setmanes === 1 ? 'setmana' : 'setmanes'} · «{a.millor_canco}», lloc {a.millor_posicio} del {a.millor_top}
                          </p>
                        </div>
                      </Link>
                    </li>
                  ))}
                </ul>
              </Glass>
            )}

            {r && r.linia.length > 1 && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">setmana a setmana</Kicker>
                <Crit as="h2" className="rd-cc-h2">L'EVOLUCIÓ</Crit>
                <p className="text-xs text-white/55 mt-2">
                  Quantes cançons del segell hi havia a algun top cada setmana; en groc, les setmanes amb un número 1.
                  {r.ratxa.setmanes > 1 && <> La ratxa més llarga: {r.ratxa.setmanes} setmanes seguides, del {dataCurta(r.ratxa.inici)} al {dataCurta(r.ratxa.final)}.</>}
                </p>
                <Linia linia={r.linia} />
              </Glass>
            )}

            {r && (
              <Glass className="rd-cc-card">
                <Kicker color="var(--color-tq-yellow)">les cançons de l'any</Kicker>
                <Crit as="h2" className="rd-cc-h2">AL TOP</Crit>
                <ul className="flex flex-col gap-3 mt-3">
                  {r.llista_cancons.map(c => (
                    <li key={c.slug}>
                      <Link to={cancoUrl({ cancoSlug: c.slug, artistaSlug: c.artista_slug, albumSlug: c.album_slug })} className="rd-trow">
                        <RdCover src={c.imatge_url ? deezerImg(c.imatge_url, 120) : null} label={c.nom} alt={c.nom} size={48} radius={8} />
                        <div className="min-w-0 flex-1">
                          <p className="rd-trow-title">{c.nom}</p>
                          <p className="rd-trow-artist">
                            {c.artista} · lloc {c.millor_posicio} del {c.millor_top} · {c.setmanes} {c.setmanes === 1 ? 'setmana' : 'setmanes'}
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
              <Crit as="h2" className="rd-cc-h2">SOU DEL SEGELL?</Crit>
              <p className="text-sm text-white/80 mt-3">
                Amb un sol compte podeu portar els perfils dels vostres artistes: confirmar cançons, corregir dades i rebre un avís cada vegada que algú entra a un top. Escriviu-nos i us hi donem accés.
              </p>
              <div className="mt-4">
                <a href={`mailto:info@topquaranta.cat?subject=${assumpte}`} className="rd-btn rd-btn--hot">Escriviu-nos</a>
              </div>
            </Glass>
            <Glass className="rd-cc-card">
              <Kicker color="var(--color-tq-yellow)">d'on surten les dades</Kicker>
              <ul className="list-disc pl-5 mt-3 text-sm text-white/75 flex flex-col gap-1">
                <li>Hi compten les cançons publicades amb aquest segell segons Deezer.</li>
                <li>Els tops de TopQuaranta van començar el 13 d'abril de 2026.</li>
                <li>Les posicions es calculen amb les visualitzacions setmanals a YouTube.</li>
                <li>Si hi falta un artista o n'hi sobra un, digueu-nos-ho: aquesta pàgina és nova.</li>
              </ul>
            </Glass>
          </aside>
        </div>
      </Band>
    </>
  )
}
