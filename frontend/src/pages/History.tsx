import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ChevronLeft, ChevronRight, FileStack, Loader2, Search, Trash2 } from 'lucide-react'
import { ExportButtons } from '../components/ExportButtons'
import { GlassCard } from '../components/GlassCard'
import { PageHeader } from '../components/ui/PageHeader'
import { Badge } from '../components/ui/Badge'
import { EmptyState } from '../components/ui/EmptyState'
import { useDebounce } from '../hooks/useDebounce'
import { deletePresentation, listPresentations } from '../lib/api'
import { MODE_LABELS, THEME_LABELS, formatStatus } from '../lib/format'
import type { Presentation } from '../lib/types'

const PAGE_SIZE = 10

export function History() {
  const [items, setItems] = useState<Presentation[]>([])
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [pages, setPages] = useState(1)
  const [deleting, setDeleting] = useState<string | null>(null)

  const debouncedQuery = useDebounce(query, 350)

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await listPresentations({
        page,
        limit: PAGE_SIZE,
        q: debouncedQuery || undefined,
      })
      setItems(data.items)
      setTotal(data.total)
      setPages(data.pages)
    } catch {
      setItems([])
      setTotal(0)
      setPages(1)
    } finally {
      setLoading(false)
    }
  }, [page, debouncedQuery])

  useEffect(() => {
    setPage(1)
  }, [debouncedQuery])

  useEffect(() => {
    load()
  }, [load])

  async function handleDelete(id: string) {
    if (!confirm('Delete this presentation from history?')) return
    setDeleting(id)
    try {
      await deletePresentation(id)
      await load()
    } catch {
      alert('Could not delete presentation')
    } finally {
      setDeleting(null)
    }
  }

  return (
    <div className="flex-1 overflow-y-auto p-8">
      <PageHeader
        title="Presentation History"
        description={`${total} presentation${total === 1 ? '' : 's'} — server-paginated for scale`}
        action={
          <Link to="/workspace" className="btn-primary">
            New Presentation
          </Link>
        }
      />

      <div className="relative mb-6">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search by title or topic…"
          className="input-field pl-10"
        />
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
        </div>
      ) : items.length === 0 ? (
        <EmptyState
          icon={FileStack}
          title={debouncedQuery ? 'No matches' : 'No history yet'}
          description={
            debouncedQuery ? 'Try a different search term.' : 'Create your first presentation in the workspace.'
          }
          action={
            !debouncedQuery && (
              <Link to="/workspace" className="btn-primary">
                Go to Workspace
              </Link>
            )
          }
        />
      ) : (
        <>
          <div className="space-y-3">
            {items.map((p) => (
              <GlassCard key={p.id} className="flex flex-wrap items-center justify-between gap-4">
                <div className="min-w-0 flex-1">
                  <div className="mb-2 flex flex-wrap gap-2">
                    <Badge variant={p.status === 'completed' ? 'success' : 'default'}>{formatStatus(p.status)}</Badge>
                    <Badge variant="info">{MODE_LABELS[p.mode]}</Badge>
                    <Badge variant="default">{THEME_LABELS[p.theme]}</Badge>
                  </div>
                  <h3 className="truncate font-semibold text-white">{p.title}</h3>
                  <p className="text-sm text-slate-500">{p.topic}</p>
                  <p className="mt-1 text-xs text-slate-600">{p.slides.length} slides</p>
                </div>
                <div className="flex items-center gap-2">
                  <ExportButtons presentationId={p.id} title={p.title} status={p.status} />
                  <button
                    type="button"
                    onClick={() => handleDelete(p.id)}
                    disabled={deleting === p.id}
                    className="rounded-lg p-2 text-slate-500 transition hover:bg-red-500/10 hover:text-red-400 disabled:opacity-50"
                    title="Delete"
                  >
                    {deleting === p.id ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <Trash2 className="h-4 w-4" />
                    )}
                  </button>
                </div>
              </GlassCard>
            ))}
          </div>

          {pages > 1 && (
            <div className="mt-6 flex items-center justify-between">
              <p className="text-sm text-slate-500">
                Page {page} of {pages} · {total} total
              </p>
              <div className="flex gap-2">
                <button
                  type="button"
                  disabled={page <= 1}
                  onClick={() => setPage((p) => p - 1)}
                  className="btn-secondary inline-flex items-center gap-1 py-2 disabled:opacity-40"
                >
                  <ChevronLeft className="h-4 w-4" /> Prev
                </button>
                <button
                  type="button"
                  disabled={page >= pages}
                  onClick={() => setPage((p) => p + 1)}
                  className="btn-secondary inline-flex items-center gap-1 py-2 disabled:opacity-40"
                >
                  Next <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
