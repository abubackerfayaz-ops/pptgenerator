import { cn } from '../lib/utils'
import { MODE_LABELS } from '../lib/format'
import type { PresentationMode } from '../lib/types'

const MODES = Object.keys(MODE_LABELS) as PresentationMode[]

export function ModePicker({ value, onChange }: { value: PresentationMode; onChange: (m: PresentationMode) => void }) {
  return (
    <div className="mt-2 flex max-h-40 flex-col gap-1.5 overflow-y-auto pr-1">
      {MODES.map((m) => (
        <button
          key={m}
          type="button"
          onClick={() => onChange(m)}
          className={cn(
            'rounded-lg border px-3 py-2 text-left text-sm transition',
            value === m
              ? 'border-indigo-500/60 bg-indigo-500/15 text-indigo-200'
              : 'border-slate-700/80 text-slate-400 hover:border-slate-600 hover:bg-slate-800/40',
          )}
        >
          {MODE_LABELS[m]}
        </button>
      ))}
    </div>
  )
}
