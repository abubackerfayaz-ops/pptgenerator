import { useState } from 'react'
import { Mic, Loader2 } from 'lucide-react'
import { analyzeVoice } from '../lib/api'
import type { VoiceAnalysis } from '../lib/types'
import { GlassCard } from './GlassCard'

export function VoicePanel({ slideCount }: { slideCount: number }) {
  const [text, setText] = useState('')
  const [result, setResult] = useState<VoiceAnalysis | null>(null)
  const [loading, setLoading] = useState(false)

  async function handleAnalyze() {
    if (!text.trim()) return
    setLoading(true)
    try {
      setResult(await analyzeVoice(text, slideCount))
    } finally {
      setLoading(false)
    }
  }

  return (
    <GlassCard>
      <div className="mb-3 flex items-center gap-2">
        <div className="rounded-lg bg-violet-500/20 p-2">
          <Mic className="h-4 w-4 text-violet-400" />
        </div>
        <div>
          <p className="text-sm font-medium text-white">Voice Practice</p>
          <p className="text-xs text-slate-500">Analyze pacing, fillers & confidence</p>
        </div>
      </div>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Paste your practice transcript here…"
        rows={4}
        className="input-field"
      />
      <button
        type="button"
        onClick={handleAnalyze}
        disabled={loading || !text.trim()}
        className="btn-secondary mt-3 flex w-full items-center justify-center gap-2"
      >
        {loading && <Loader2 className="h-4 w-4 animate-spin" />}
        Analyze Delivery
      </button>
      {result && (
        <div className="mt-4 grid grid-cols-2 gap-3">
          <Metric label="Confidence" value={`${(result.confidence_score * 100).toFixed(0)}%`} />
          <Metric label="Pace" value={`${result.words_per_minute} WPM`} />
          <Metric label="Filler words" value={String(result.filler_word_count)} />
          <Metric label="Detected" value={result.filler_words.slice(0, 2).join(', ') || '—'} />
          <p className="col-span-2 rounded-lg bg-slate-800/60 p-3 text-xs text-slate-400">{result.pacing_feedback}</p>
          <ul className="col-span-2 space-y-1 text-xs text-indigo-300/90">
            {result.suggestions.map((s) => (
              <li key={s}>→ {s}</li>
            ))}
          </ul>
        </div>
      )}
    </GlassCard>
  )
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-slate-700/80 bg-slate-900/50 p-3">
      <p className="text-[10px] uppercase tracking-wide text-slate-500">{label}</p>
      <p className="mt-1 text-lg font-semibold text-white">{value}</p>
    </div>
  )
}
