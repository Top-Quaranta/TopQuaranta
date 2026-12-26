/**
 * StaffVideosDubtososPage — /staff/videos-dubtosos
 *
 * A YouTube video belongs to one song. These are the ones neither the
 * rule (full title, album, length, first release) nor the assisted pass
 * could settle: the video's own title and length next to each
 * song's, and one click to leave it on a single song — or on none.
 */
import { useCallback, useEffect, useState } from 'react'
import { api } from '../../lib/api'
import { EmptyState, PageHeader } from '../../components/rd/surface'

const mmss = (s) => (s == null ? '—' : `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`)

export default function StaffVideosDubtososPage() {
  const [files, setFiles] = useState(null)
  const [error, setError] = useState(null)

  const carrega = useCallback(() => {
    api.get('/staff/videos-dubtosos/').then(d => setFiles(d.results)).catch(e => setError(e.message))
  }, [])
  useEffect(() => { carrega() }, [carrega])

  async function assigna(video_id, canco) {
    try {
      await api.post('/staff/videos-dubtosos/assignar/', { video_id, canco })
      setFiles(fs => fs.filter(f => f.video_id !== video_id))
    } catch (e) { setError(e.message) }
  }

  return (
    <section>
      <PageHeader
        title="Vídeos dubtosos"
        subtitle={files ? `${files.length} vídeos de YouTube que ni la regla ni la passada assistida han sabut posar en una cançó. Un vídeo només pot ser d'una: tria quina.` : 'Carregant…'}
      />
      {error && <p className="text-sm text-red-300 mb-4">{error}</p>}
      {files?.length === 0 && <EmptyState>Cap vídeo en dubte.</EmptyState>}
      <div className="flex flex-col gap-4 max-w-3xl">
        {files?.map(f => (
          <div key={f.video_id} className="rounded-xl p-4" style={{ background: 'rgba(255,255,255,0.05)', border: '1px solid rgba(255,255,255,0.08)' }}>
            <p className="font-semibold text-white">
              <a className="underline hover:text-tq-yellow" href={`https://www.youtube.com/watch?v=${f.video_id}`} target="_blank" rel="noopener noreferrer">{f.titol || f.video_id} ↗</a>
              <span className="ml-2 text-sm font-normal text-white/60 tabular-nums">{mmss(f.durada)}</span>
            </p>
            <p className="text-xs text-white/50 mt-1">{f.album ? `Disc segons YouTube: ${f.album} · ` : ''}per què és dubtós: {f.motiu}</p>
            <ul className="mt-3 flex flex-col gap-2">
              {f.cancons.map(c => (
                <li key={c.pk} className="flex items-center justify-between gap-3 text-sm">
                  <span className="min-w-0">
                    <span className="text-white">{c.nom}</span>
                    <span className="text-white/55"> · {c.album || 'sense disc'} · {mmss(c.durada)} · {c.data || 'sense data'}{c.verificada ? '' : ' · no aprovada'}</span>
                  </span>
                  <button type="button" onClick={() => assigna(f.video_id, c.pk)} className="text-xs underline text-tq-yellow whitespace-nowrap">És d'aquesta</button>
                </li>
              ))}
            </ul>
            <button type="button" onClick={() => assigna(f.video_id, null)} className="text-xs underline text-white/60 mt-3">No és de cap d'aquestes</button>
          </div>
        ))}
      </div>
    </section>
  )
}
