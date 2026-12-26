/**
 * rd/TaulaCancons — the year's songs as a compact table (artist and
 * label year pages). Best position first; long lists fold after `cap`.
 */
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { cancoUrl } from '../../lib/urls'
import { deezerImg } from '../../lib/img'
import { RdCover } from './primitives'

export default function TaulaCancons({ cancons, artistaSlug, ambArtista = false, cap = 12 }) {
  const [totes, setTotes] = useState(false)
  const files = totes ? cancons : cancons.slice(0, cap)
  const th = 'text-left text-[10px] uppercase tracking-wider text-white/45 font-semibold pb-2'
  return (
    <>
      <table className="w-full mt-3 text-sm" style={{ borderCollapse: 'collapse' }}>
        <thead>
          <tr>
            <th scope="col" className={`${th} w-12`}>Lloc</th>
            <th scope="col" className={th}>Cançó</th>
            <th scope="col" className={`${th} hidden sm:table-cell`}>Top</th>
            <th scope="col" className={`${th} text-right w-14`}>Setm.</th>
          </tr>
        </thead>
        <tbody>
          {files.map(c => (
            <tr key={c.slug} style={{ borderTop: '1px solid rgba(255,255,255,0.08)' }}>
              <td className="py-2 pr-2 align-middle tabular-nums font-bold" style={{ color: c.millor_posicio === 1 ? 'var(--color-tq-yellow)' : '#fff', fontSize: 16 }}>
                {c.millor_posicio}
              </td>
              <td className="py-2 pr-2 align-middle min-w-0">
                <Link to={cancoUrl({ cancoSlug: c.slug, artistaSlug: c.artista_slug || artistaSlug, albumSlug: c.album_slug })} className="flex items-center gap-3 hover:underline">
                  <RdCover src={c.imatge_url ? deezerImg(c.imatge_url, 120) : null} label={c.nom} alt="" size={36} radius={6} />
                  <span className="min-w-0">
                    <span className="block text-white font-semibold leading-tight">{c.nom}</span>
                    {ambArtista && <span className="block text-xs text-white/60">{c.artista}</span>}
                    <span className="block text-xs text-white/50 sm:hidden first-letter:uppercase">{c.millor_top}</span>
                  </span>
                </Link>
              </td>
              <td className="py-2 pr-2 align-middle text-xs text-white/65 hidden sm:table-cell whitespace-nowrap first-letter:uppercase">{c.millor_top}</td>
              <td className="py-2 align-middle text-right tabular-nums text-white/85">{c.setmanes}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {cancons.length > cap && (
        <button type="button" onClick={() => setTotes(v => !v)} className="rd-btn rd-btn--ghost mt-3" style={{ fontSize: 13, padding: '8px 14px' }}>
          {totes ? 'Mostra-me\'n menys' : `Mostra-les totes (${cancons.length})`}
        </button>
      )}
    </>
  )
}
