import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bot, CheckCircle2, FileStack, Loader2, Plus } from 'lucide-react'
import { GlassCard } from '../components/GlassCard'
import { PageHeader } from '../components/ui/PageHeader'
import { StatCard } from '../components/ui/StatCard'
import { Badge } from '../components/ui/Badge'
import { EmptyState } from '../components/ui/EmptyState'
import { listPresentations } from '../lib/api'
import { MODE_LABELS, formatStatus } from '../lib/format'
import type { Presentation } from '../lib/types'

export function Dashboard() {
  const [items, setItems] = useState<Presentation[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    listPresentations({ page: 1, limit: 20 })
      .then((data) => setItems(data.items))
      .catch(() => setItems([]))
      .finally(() => setLoading(false))
  }, [])

  const completed = items.filter((i) => i.status === 'completed').length
  const totalSlides = items.reduce((n, p) => n + (p.slides?.length || 0), 0)

  return (
    <div className="flex-1 overflow-y-auto p-8">
      <PageHeader
        title="Dashboard"
        description="Overview of your research presentations"
        action={
          <Link to="/workspace" className="btn-primary">
            <Plus className="h-4 w-4" /> New Project
          </Link>
        }
      />

      <div className="mb-8 grid gap-4 sm:grid-cols-3">
        <StatCard label="Total Projects" value={items.length} icon={FileStack} />
        <StatCard label="Completed" value={completed} icon={CheckCircle2} accent="text-emerald-400" />
        <StatCard label="Slides Generated" value={totalSlides} icon={Bot} accent="text-indigo-400" />
      </div>

      <GlassCard>
        <h2 className="mb-4 font-semibold text-white">Recent Projects</h2>
        {loading ? (
          <div className="flex justify-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-indigo-400" />
          </div>
        ) : items.length === 0 ? (
          <EmptyState
            icon={FileStack}
            title="No projects yet"
            description="Start your first autonomous research presentation in the workspace."
            action={
              <Link to="/workspace" className="btn-primary">
                Open Workspace
              </Link>
            }
          />
        ) : (
          <ul className="divide-y divide-slate-800/80">
            {items.slice(0, 8).map((p) => (
              <li key={p.id}>
                <Link
                  to="/workspace"
                  className="flex items-center justify-between gap-4 py-4 transition hover:bg-slate-800/20 -mx-2 px-2 rounded-lg"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="rounded-lg bg-slate-800 p-2">
                      <FileStack className="h-5 w-5 text-indigo-400" />
                    </div>
                    <div className="min-w-0">
                      <p className="truncate font-medium text-slate-200">{p.title}</p>
                      <p className="truncate text-xs text-slate-500">{p.topic}</p>
                    </div>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <Badge variant="info">{MODE_LABELS[p.mode]}</Badge>
                    <Badge variant={p.status === 'completed' ? 'success' : 'default'}>
                      {formatStatus(p.status)}
                    </Badge>
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </GlassCard>
    </div>
  )
}
