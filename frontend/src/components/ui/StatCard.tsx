import type { LucideIcon } from 'lucide-react'
import { cn } from '../../lib/utils'
import { GlassCard } from '../GlassCard'

export function StatCard({
  label,
  value,
  icon: Icon,
  accent = 'text-white',
}: {
  label: string
  value: string | number
  icon: LucideIcon
  accent?: string
}) {
  return (
    <GlassCard>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-slate-400">{label}</p>
          <p className={cn('mt-2 text-3xl font-bold tabular-nums', accent)}>{value}</p>
        </div>
        <div className="rounded-lg bg-indigo-500/10 p-2.5">
          <Icon className="h-5 w-5 text-indigo-400" />
        </div>
      </div>
    </GlassCard>
  )
}
