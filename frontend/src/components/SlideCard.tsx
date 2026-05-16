import { Clock, AlertTriangle } from 'lucide-react'
import { ChartPreview } from './ChartPreview'
import { GlassCard } from './GlassCard'
import { Badge } from './ui/Badge'
import type { SlideItem } from '../lib/types'

export function SlideCard({ slide, index }: { slide: SlideItem; index: number }) {
  const confidencePct = Math.round(slide.confidence * 100)

  return (
    <GlassCard>
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-indigo-500/20 text-sm font-bold text-indigo-300">
            {index + 1}
          </span>
          <h3 className="font-medium text-white">{slide.title}</h3>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {slide.needs_source && (
            <Badge variant="warning">
              <AlertTriangle className="mr-1 inline h-3 w-3" />
              Needs source
            </Badge>
          )}
          <Badge variant="info">
            <Clock className="mr-1 inline h-3 w-3" />
            {slide.estimated_seconds}s
          </Badge>
        </div>
      </div>

      {slide.bullets.length > 0 && (
        <ul className="mt-4 space-y-2 border-l-2 border-indigo-500/30 pl-4">
          {slide.bullets.map((b) => (
            <li key={b} className="text-sm text-slate-300">
              {b}
            </li>
          ))}
        </ul>
      )}

      {slide.chart && <ChartPreview chart={slide.chart} />}

      {slide.speaking_points.length > 0 && (
        <div className="mt-4 rounded-lg bg-slate-800/50 p-3">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Speaking points</p>
          <ul className="mt-2 space-y-1 text-sm text-slate-400">
            {slide.speaking_points.map((p) => (
              <li key={p}>• {p}</li>
            ))}
          </ul>
        </div>
      )}

      {slide.speaker_notes && (
        <p className="mt-4 border-t border-slate-800 pt-3 text-sm leading-relaxed text-slate-400">
          <span className="font-medium text-slate-300">Speaker notes: </span>
          {slide.speaker_notes}
        </p>
      )}

      <div className="mt-4 flex items-center gap-2">
        <span className="text-xs text-slate-500">Confidence</span>
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-slate-800">
          <div
            className={`h-full rounded-full transition-all ${
              confidencePct >= 80 ? 'bg-emerald-500' : confidencePct >= 60 ? 'bg-amber-500' : 'bg-red-500'
            }`}
            style={{ width: `${confidencePct}%` }}
          />
        </div>
        <span className="text-xs tabular-nums text-slate-400">{confidencePct}%</span>
      </div>
    </GlassCard>
  )
}
