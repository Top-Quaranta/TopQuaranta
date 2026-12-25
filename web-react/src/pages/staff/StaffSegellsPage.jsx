/**
 * StaffSegellsPage — /staff/segells
 *
 * Read-only: record labels with two or more artists, by how many of
 * them charted this year. Who to write to first; each row links to the
 * label's public year page (the thing we send them).
 */
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../lib/api'
import { EmptyState, PageHeader, Table, TableCard, Td, Th, THead, Tr } from '../../components/rd/surface'

export default function StaffSegellsPage() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.get('/staff/segells/').then(setData).catch(e => setError(e.message))
  }, [])

  return (
    <section>
      <PageHeader
        title="Segells"
        subtitle={data ? `${data.results.length} segells amb dos artistes o més (àlbums des del ${data.any - 1}). Sense autoedicions ni distribuïdores.` : 'Carregant…'}
      />
      {error && <p className="text-sm text-red-300 mb-4">{error}</p>}
      <TableCard>
        <Table>
          <THead>
            <tr>
              <Th>Segell</Th>
              <Th title="Artistes aprovats amb algun àlbum d'aquest segell">Artistes</Th>
              <Th title="D'aquests, quants han estat a algun top aquest any">Al top</Th>
            </tr>
          </THead>
          <tbody>
            {data?.results.length === 0 && (
              <tr><td colSpan={3}><EmptyState>Encara no hi ha segells carregats.</EmptyState></td></tr>
            )}
            {data?.results.map(s => (
              <Tr key={s.slug}>
                <Td>
                  <Link to={`/segell/${s.slug}/${data.any}`} className="font-semibold underline hover:text-tq-yellow">{s.nom}</Link>
                </Td>
                <Td className="tabular-nums">{s.artistes}</Td>
                <Td className="tabular-nums font-semibold">{s.al_top}</Td>
              </Tr>
            ))}
          </tbody>
        </Table>
      </TableCard>
    </section>
  )
}
