import { motion } from 'framer-motion'
import {
  CheckCircle2,
  Circle,
  Loader2,
  Search,
  FileText,
  Layout,
  BarChart3,
  Mic,
  ShieldCheck,
  Presentation,
} from 'lucide-react'
import type { AgentStep } from '../lib/types'
import { cn } from '../lib/utils'

const STEPS: { id: AgentStep; label: string; icon: typeof Search }[] = [
  { id: 'research', label: 'Research Agent', icon: Search },
  { id: 'summarizer', label: 'Summarizer Agent', icon: FileText },
  { id: 'slide_planner', label: 'Slide Planner', icon: Layout },
  { id: 'visual', label: 'Visual Agent', icon: BarChart3 },
  { id: 'speaker', label: 'Speaker Agent', icon: Mic },
  { id: 'reviewer', label: 'Reviewer Agent', icon: ShieldCheck },
  { id: 'ppt_generation', label: 'PPT Generation', icon: Presentation },
]

const ORDER = STEPS.map((s) => s.id)

export function AgentProgress({
  currentStep,
  progress,
  message,
}: {
  currentStep?: AgentStep | null
  progress: number
  message: string
}) {
  const currentIdx = currentStep ? ORDER.indexOf(currentStep) : -1

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between text-sm">
        <span className="text-slate-400">{message}</span>
        <span className="font-mono font-medium text-indigo-400">{progress}%</span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
        <motion.div
          className="h-full rounded-full bg-gradient-to-r from-indigo-500 via-violet-500 to-fuchsia-500"
          initial={{ width: 0 }}
          animate={{ width: `${progress}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
      <ul className="space-y-1.5">
        {STEPS.map((step, i) => {
          const done = currentIdx > i || currentStep === 'completed'
          const active = currentStep === step.id
          const Icon = step.icon
          return (
            <li
              key={step.id}
              className={cn(
                'flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors',
                active && 'bg-indigo-500/15 text-indigo-200 ring-1 ring-indigo-500/30',
                done && !active && 'text-emerald-400/90',
                !done && !active && 'text-slate-500',
              )}
            >
              {done ? (
                <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-400" />
              ) : active ? (
                <Loader2 className="h-4 w-4 shrink-0 animate-spin text-indigo-400" />
              ) : (
                <Circle className="h-4 w-4 shrink-0 opacity-40" />
              )}
              <Icon className="h-3.5 w-3.5 shrink-0 opacity-70" />
              {step.label}
            </li>
          )
        })}
      </ul>
    </div>
  )
}
