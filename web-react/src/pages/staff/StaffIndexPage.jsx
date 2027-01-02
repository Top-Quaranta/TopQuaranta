/**
 * StaffIndexPage — /staff/index
 *
 * The weekly index added up by month, with a fixed note on what the
 * figures measure and what they do not. Staff only: the index is not
 * published and no trend is drawn from it yet.
 *
 * A month without a total (in progress, or with a week we cannot
 * compare) shows a dash, never 0 and never a partial sum.
 */
import { useEffect, useState } from 'react'
import { api } from '../../lib/api'
import { EmptyState, PageHeader, Table, TableCard, Td, Th, THead, Tr } from '../../components/rd/surface'

const xifra = (n) => (n == null ? '—' : n.toLocaleString('ca-ES', { useGrouping: 'always' }))

const nomDelMes = (mes) =>
  new Date(`${mes}-01T00:00:00Z`).toLocaleDateString('ca-ES', {
    month: 'long',
    year: 'numeric',
    timeZone: 'UTC',
  })

export default function StaffIndexPage() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    api.get('/staff/index/').then(setData).catch(e => setError(e.message))
  }, [])

  // The API answers oldest first; the month being looked at is the last one.
  const mesos = data ? [...data.results].reverse() : []

  return (
    <section>
      <PageHeader title="Índex" subtitle="La música en català a YouTube, mes a mes." />

      <TableCard className="mb-4 p-4 text-sm text-tq-ink">
        <p className="font-semibold">Què mesura</p>
        <p>
          Les visualitzacions que han sumat a YouTube en una setmana les cançons verificades de menys
          d’un any que hi tenim aparellades. Cada setmana compta al mes del seu dissabte.
        </p>
        <p className="font-semibold mt-2">Què no mesura</p>
        <p>
          No és tota l’escolta: ni Spotify, ni ràdio, ni directes. La suma també puja quan aparellem
          més vídeos o decidim més cançons, i els mesos passats poden canviar. Un guió vol dir que no
          ho sabem: el mes no ha acabat o li falta alguna setmana. No es publica ni se’n trauen
          tendències fins que la cua haja estat al dia uns quants mesos.
        </p>
      </TableCard>

      {error && <p className="text-sm text-red-300 mb-4">{error}</p>}
      {!data && !error && <p className="text-sm text-white/70">Carregant…</p>}

      {data && (
        <TableCard>
          <Table>
            <THead>
              <tr>
                <Th>Mes</Th>
                <Th title="Setmanes calculades sobre els dissabtes que té el mes">Setmanes</Th>
                <Th>Visualitzacions</Th>
                <Th title="Mitjana setmanal">Cançons mesurades</Th>
                <Th>Cançons noves</Th>
                <Th title="Artistes que entren per primera vegada a un top">Debuts</Th>
              </tr>
            </THead>
            <tbody>
              {mesos.length === 0 && (
                <tr><td colSpan={6}><EmptyState>Encara no hi ha cap setmana calculada.</EmptyState></td></tr>
              )}
              {mesos.map(m => (
                <Tr key={m.mes}>
                  <Td className="font-semibold whitespace-nowrap">{nomDelMes(m.mes)}</Td>
                  <Td className="tabular-nums">{m.setmanes} de {m.setmanes_del_mes}</Td>
                  <Td className="tabular-nums">{xifra(m.visualitzacions)}</Td>
                  <Td className="tabular-nums">{xifra(m.cancons_mesurades)}</Td>
                  <Td className="tabular-nums">{xifra(m.cancons_noves)}</Td>
                  <Td className="tabular-nums">{xifra(m.artistes_debut)}</Td>
                </Tr>
              ))}
            </tbody>
          </Table>
        </TableCard>
      )}
    </section>
  )
}
