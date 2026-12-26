/**
 * StaffAvuiPage — /staff/avui («les 25 de hui»)
 *
 * The day's share of pending songs as a playlist: one song at a time,
 * its 30-second preview playing, and three answers — it is in Catalan
 * (approve), it is not (reject), not sure (skip). After each answer the
 * next one starts by itself. Keys: A / R / S, space to pause.
 * No classifier output on screen, on purpose: each answer is a clean label.
 */
import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from '../../lib/api'
import { deezerImg } from '../../lib/img'
import { PageHeader } from '../../components/rd/surface'

export default function StaffAvuiPage() {
  const [data, setData] = useState(null)
  const [i, setI] = useState(0)
  const [fetes, setFetes] = useState(0)
  const [fragment, setFragment] = useState({ pk: null, url: '' })
  const [ocupat, setOcupat] = useState(false)
  const [error, setError] = useState(null)
  const audio = useRef(null)

  const carrega = useCallback((n) => {
    api.get(`/staff/avui/${n ? `?n=${n}` : ''}`)
      .then(d => { setData(d); setFetes(d.fetes); setI(0) })
      .catch(e => setError(e.message))
  }, [])
  useEffect(() => { carrega() }, [carrega])

  const actual = data?.results[i]

  // A fresh preview for the current song; it starts on its own once the
  // user has pressed anything on the page (browsers block autoplay before).
  const preview = actual && fragment.pk === actual.pk ? fragment.url : ''
  useEffect(() => {
    if (!actual) return
    let viu = true
    api.get(`/staff/cancons/${actual.pk}/preview/`)
      .then(d => { if (viu) setFragment({ pk: actual.pk, url: d.preview_url || '' }) })
      .catch(() => {})
    return () => { viu = false }
  }, [actual])
  useEffect(() => {
    if (preview && audio.current) audio.current.play().catch(() => {})
  }, [preview])

  const respon = useCallback(async (accio) => {
    if (!actual || ocupat) return
    if (accio !== 'salta') {
      setOcupat(true)
      try {
        await api.post('/staff/cancons/accio/', accio === 'aprovar'
          ? { action: 'aprovar', ids: [actual.pk] }
          : { action: 'rebutjar', ids: [actual.pk], motiu: 'desvincular_canco' })
        setFetes(f => f + 1)
      } catch (e) { setError(e.message); setOcupat(false); return }
      setOcupat(false)
    }
    setI(n => n + 1)
  }, [actual, ocupat])

  useEffect(() => {
    const tecla = (e) => {
      if (e.target.tagName === 'INPUT' || e.metaKey || e.ctrlKey) return
      const k = e.key.toLowerCase()
      if (k === 'a') respon('aprovar')
      else if (k === 'r') respon('rebutjar')
      else if (k === 's') respon('salta')
      else if (k === ' ' && audio.current) { e.preventDefault(); audio.current.paused ? audio.current.play() : audio.current.pause() }
    }
    window.addEventListener('keydown', tecla)
    return () => window.removeEventListener('keydown', tecla)
  }, [respon])

  const objectiu = data?.objectiu || 25
  const subtitle = data
    ? `${Math.min(fetes, objectiu)} de ${objectiu} fetes avui · ${data.cua} a la cua. Primer les que ja tenen vídeo i poden entrar al top.`
    : 'Carregant…'

  return (
    <section>
      <PageHeader title="Les 25 de hui" subtitle={subtitle} />
      {error && <p className="text-sm text-red-300 mb-4">{error}</p>}
      {data?.spotify_url && (
        <p className="text-sm mb-4">
          <a className="underline text-tq-yellow" href={data.spotify_url} target="_blank" rel="noopener noreferrer">Les mateixes cançons, a Spotify ↗</a>
          <span className="text-white/50">
            {data.decidir_a_spotify
              ? ' · també s\'hi decideix: si treus una cançó de la llista queda rebutjada; si l\'escoltes i no la treus, aprovada. S\'aplica cada dues hores.'
              : ' · per escoltar-les senceres on vulguis; es decideixen aquí.'}
          </span>
        </p>
      )}
      <div className="h-2 rounded bg-white/10 mb-6 max-w-xl" role="progressbar" aria-valuemin={0} aria-valuemax={objectiu} aria-valuenow={Math.min(fetes, objectiu)}>
        <div className="h-2 rounded bg-tq-yellow" style={{ width: `${Math.min(100, (fetes / objectiu) * 100)}%` }} />
      </div>

      {data && !actual && (
        <div className="max-w-xl">
          <p className="text-white/85 mb-4">
            {fetes >= objectiu ? `Fet: ${fetes} cançons decidides avui.` : data.cua === 0 ? 'No queda res a la cua.' : 'Has passat per totes les d\'aquesta tanda.'}
          </p>
          {data.cua > 0 && (
            <button type="button" onClick={() => carrega(25)} className="rd-btn rd-btn--ghost">25 més</button>
          )}
        </div>
      )}

      {actual && (
        <div className="max-w-xl">
          <div className="flex gap-5 items-center">
            {actual.imatge_url
              ? <img src={deezerImg(actual.imatge_url, 250)} alt="" width={132} height={132} style={{ borderRadius: 12, objectFit: 'cover' }} />
              : <div style={{ width: 132, height: 132, borderRadius: 12, background: 'rgba(255,255,255,0.08)' }} />}
            <div className="min-w-0">
              <p className="text-2xl font-bold text-white leading-tight">{actual.nom}</p>
              <p className="text-white/80 mt-1">{actual.artista}</p>
              <p className="text-sm text-white/50 mt-1">{actual.album}{actual.data ? ` · ${actual.data}` : ''}</p>
              <p className="text-xs mt-2 flex gap-3">
                {actual.youtube_video_id && <a className="underline text-tq-yellow" href={`https://www.youtube.com/watch?v=${actual.youtube_video_id}`} target="_blank" rel="noopener noreferrer">Vídeo sencer ↗</a>}
                {actual.deezer_id && <a className="underline text-tq-yellow" href={`https://www.deezer.com/track/${actual.deezer_id}`} target="_blank" rel="noopener noreferrer">Deezer ↗</a>}
              </p>
            </div>
          </div>
          <audio ref={audio} key={actual.pk} src={preview || undefined} controls className="w-full mt-5" />
          {!preview && <p className="text-xs text-white/45 mt-1">Sense fragment d'àudio: fes servir l'enllaç.</p>}
          <div className="flex flex-wrap gap-3 mt-6">
            <button type="button" disabled={ocupat} onClick={() => respon('aprovar')} className="rd-btn rd-btn--hot">És en català <kbd className="ml-2 text-xs opacity-60">A</kbd></button>
            <button type="button" disabled={ocupat} onClick={() => respon('rebutjar')} className="rd-btn rd-btn--ghost">No ho és <kbd className="ml-2 text-xs opacity-60">R</kbd></button>
            <button type="button" disabled={ocupat} onClick={() => respon('salta')} className="rd-btn rd-btn--ghost">No ho sé <kbd className="ml-2 text-xs opacity-60">S</kbd></button>
          </div>
          <p className="text-xs text-white/45 mt-4">Cançó {i + 1} de {data.results.length} d'aquesta tanda · espai per pausar.</p>
        </div>
      )}
    </section>
  )
}
