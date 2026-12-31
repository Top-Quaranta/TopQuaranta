/**
 * StaffRebutjosAutoPage — /staff/rebutjos-automatics
 *
 * Audit of the automatic rejections (audio in another language, or a
 * homonym sharing the Deezer profile): a random sample of the last week's rejections, each with a
 * preview to listen to and a one-click undo that restores and approves
 * the song.
 */
import { useEffect, useState } from 'react'
import { api } from '../../lib/api'
import { EmptyState, PageHeader, Table, TableCard, Td, Th, THead, Tr } from '../../components/rd/surface'

export default function StaffRebutjosAutoPage() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [desfets, setDesfets] = useState({})

  const carrega = () => api.get('/staff/rebutjos-automatics/').then(setData).catch(e => setError(e.message))
  useEffect(() => { carrega() }, [])

  async function desfer(pk) {
    try {
      await api.post(`/staff/rebutjos-automatics/${pk}/desfer/`, {})
      setDesfets(d => ({ ...d, [pk]: true }))
    } catch (e) { setError(e.message) }
  }

  return (
    <section>
      <PageHeader
        title="Rebutjos automàtics"
        subtitle={data
          ? `${data.total} cançons rebutjades soles (àudio en una altra llengua, o d'un homònim que comparteix perfil a Deezer); ${data.recents} els últims ${data.dies} dies; ${data.desfets} desfetes. Ací en tens una mostra a l'atzar: si alguna és en català, desfés-la i queda aprovada.`
          : 'Carregant…'}
      />
      {error && <p className="text-sm text-red-300 mb-4">{error}</p>}
      <button type="button" onClick={carrega} className="text-xs underline text-tq-yellow mb-3">Una altra mostra</button>
      <TableCard>
        <Table>
          <THead>
            <tr>
              <Th>Cançó</Th>
              <Th>Artista</Th>
              <Th title="Llengua que ha sentit el model d'àudio i amb quina seguretat, o «un altre artista» si és d'un homònim">Motiu</Th>
              <Th>Escolta</Th>
              <Th>Data</Th>
              <Th />
            </tr>
          </THead>
          <tbody>
            {data?.results.length === 0 && (
              <tr><td colSpan={6}><EmptyState>Cap rebuig automàtic aquests dies.</EmptyState></td></tr>
            )}
            {data?.results.map(r => (
              <Tr key={r.pk}>
                <Td className="font-semibold">{r.canco}<span className="block text-xs text-white/50 font-normal">{r.album}</span></Td>
                <Td>{r.artista}</Td>
                <Td className="whitespace-nowrap tabular-nums">{r.altre_artista ? 'un altre artista' : <>{r.llengua || '—'} {r.seguretat ?? ''}</>}</Td>
                <Td>
                  {r.preview_url
                    ? <audio controls preload="none" src={r.preview_url} style={{ height: 30, width: 190 }} />
                    : r.deezer_id ? <a className="text-xs underline text-tq-yellow" href={`https://www.deezer.com/track/${r.deezer_id}`} target="_blank" rel="noopener noreferrer">Deezer ↗</a> : '—'}
                </Td>
                <Td className="whitespace-nowrap">{r.data}</Td>
                <Td>
                  {desfets[r.pk]
                    ? <span className="text-xs text-white/60">aprovada</span>
                    : <button type="button" onClick={() => desfer(r.pk)} className="text-xs underline text-tq-yellow whitespace-nowrap">{r.altre_artista ? 'És seua: desfés' : 'És en català: desfés'}</button>}
                </Td>
              </Tr>
            ))}
          </tbody>
        </Table>
      </TableCard>
    </section>
  )
}
