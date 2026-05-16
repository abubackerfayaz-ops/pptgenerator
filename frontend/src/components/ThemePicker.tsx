import { cn } from '../lib/utils'
import { THEME_LABELS, THEME_SWATCHES } from '../lib/format'
import type { ThemeName } from '../lib/types'

const THEMES = Object.keys(THEME_LABELS) as ThemeName[]

export function ThemePicker({ value, onChange }: { value: ThemeName; onChange: (t: ThemeName) => void }) {
  return (
    <div className="mt-2 grid grid-cols-5 gap-2">
      {THEMES.map((t) => (
        <button
          key={t}
          type="button"
          onClick={() => onChange(t)}
          className={cn(
            'group flex flex-col items-center gap-1.5 rounded-lg border p-2 transition',
            value === t ? 'border-indigo-500 bg-indigo-500/10' : 'border-slate-700 hover:border-slate-500',
          )}
          title={THEME_LABELS[t]}
        >
          <span
            className="h-8 w-full rounded-md shadow-inner ring-1 ring-white/10"
            style={{ background: THEME_SWATCHES[t] }}
          />
          <span className="text-[10px] text-slate-400 group-hover:text-slate-300">{THEME_LABELS[t]}</span>
        </button>
      ))}
    </div>
  )
}
