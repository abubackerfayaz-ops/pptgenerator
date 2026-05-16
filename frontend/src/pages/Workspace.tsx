import { motion } from 'framer-motion'
import { useCallback, useEffect, useState } from 'react'
import { Download, Loader2, Sparkles } from 'lucide-react'
import { AgentProgress } from '../components/AgentProgress'
import { GlassCard } from '../components/GlassCard'
import { ModePicker } from '../components/ModePicker'
import { SlideCard } from '../components/SlideCard'
import { ThemePicker } from '../components/ThemePicker'
import { VoicePanel } from '../components/VoicePanel'
import { Badge } from '../components/ui/Badge'
import { ExportButtons } from '../components/ExportButtons'
import { generateOutline, getJob, getPresentation, startResearch } from '../lib/api'
import { MODE_LABELS, THEME_LABELS } from '../lib/format'
import type { AgentStep, GenerateOutline, Presentation, PresentationMode, ThemeName } from '../lib/types'

export function Workspace() {
  const [topic, setTopic] = useState('')
  const [mode, setMode] = useState<PresentationMode>('academic')
  const [theme, setTheme] = useState<ThemeName>('modern')
  const [jobId, setJobId] = useState<string | null>(null)
  const [presentation, setPresentation] = useState<Presentation | null>(null)
  const [outline, setOutline] = useState<GenerateOutline | null>(null)
  const [progress, setProgress] = useState(0)
  const [step, setStep] = useState<AgentStep | null>(null)
  const [message, setMessage] = useState('')
  const [running, setRunning] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const poll = useCallback(async (id: string, presId: string) => {
    const job = await getJob(id)
    setProgress(job.progress)
    setStep(job.current_step ?? null)
    setMessage(job.message)
    if (job.status === 'completed' && job.presentation_id) {
      setPresentation(await getPresentation(job.presentation_id || presId))
      setRunning(false)
      setError(null)
      return true
    }
    if (job.status === 'failed') {
      setError(job.error || 'Pipeline failed')
      setRunning(false)
      return true
    }
    return false
  }, [])

  useEffect(() => {
    if (!jobId || !running) return
    const t = setInterval(async () => {
      try {
        const done = await poll(jobId, presentation?.id || '')
        if (done) clearInterval(t)
      } catch {
        /* retry */
      }
    }, 2000)
    return () => clearInterval(t)
  }, [jobId, running, poll, presentation?.id])

  async function handleGenerate() {
    const trimmed = topic.trim()
    if (!trimmed) {
      setError('Please enter a research topic.')
      return
    }
    setRunning(true)
    setPresentation(null)
    setOutline(null)
    setError(null)
    setProgress(0)
    setStep(null)
    try {
      const outlineData = await generateOutline(trimmed)
      setOutline(outlineData)
      const job = await startResearch({ topic: trimmed, mode, theme })
      setJobId(job.job_id)
      setMessage(job.message)
    } catch (e) {
      const msg = e instanceof Error ? e.message : 'Generation failed'
      if (e instanceof Error && e.name === 'AbortError') {
        setError('Request timed out. Check that the API is running on http://127.0.0.1:8000')
      } else if (msg.includes('Failed to fetch') || msg.includes('NetworkError')) {
        setError('Cannot reach the API. Start the backend with .\\start-api.ps1')
      } else {
        setError(msg)
      }
      setRunning(false)
    }
  }

  return (
    <motion.div className="flex flex-1 flex-col overflow-hidden">
      <header className="border-b border-slate-800/80 px-8 py-5">
        <h1 className="text-2xl font-bold text-white">Research Workspace</h1>
        <p className="text-sm text-slate-400">Configure topic, mode & theme — then run the 6-agent pipeline</p>
      </header>

      <div className="flex flex-1 gap-6 overflow-hidden p-6">
        <aside className="flex w-[400px] shrink-0 flex-col gap-4 overflow-y-auto">
          <GlassCard>
            <label className="text-sm font-medium text-slate-300">Research Topic</label>
            <input
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleGenerate()}
              placeholder="e.g. Quantum Computing, AI in Healthcare…"
              className="input-field mt-2"
            />

            <p className="mt-5 text-sm font-medium text-slate-300">Presentation Mode</p>
            <ModePicker value={mode} onChange={setMode} />

            <p className="mt-5 text-sm font-medium text-slate-300">Theme</p>
            <ThemePicker value={theme} onChange={setTheme} />

            <button
              type="button"
              onClick={handleGenerate}
              disabled={running || !topic.trim()}
              className="btn-primary mt-6 w-full"
            >
              {running ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />}
              {running ? 'Generating…' : 'Generate Presentation'}
            </button>
            {error && <p className="mt-3 text-xs text-red-400">{error}</p>}
          </GlassCard>

          {(running || jobId) && (
            <GlassCard>
              <AgentProgress currentStep={step} progress={progress} message={message} />
            </GlassCard>
          )}

          <VoicePanel slideCount={presentation?.slides.length || 1} />
        </aside>

        <section className="flex flex-1 flex-col gap-4 overflow-y-auto">
          {presentation ? (
            <>
              <GlassCard glow className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="mb-2 flex flex-wrap gap-2">
                    <Badge variant="info">{MODE_LABELS[presentation.mode]}</Badge>
                    <Badge variant="default">{THEME_LABELS[presentation.theme]}</Badge>
                    <Badge variant="success">{presentation.slides.length} slides</Badge>
                  </div>
                  <h2 className="text-xl font-semibold text-white">{presentation.title}</h2>
                  <p className="mt-1 text-sm text-slate-400">{presentation.review_summary}</p>
                </div>
                <ExportButtons
                  presentationId={presentation.id}
                  title={presentation.title}
                  status={presentation.status}
                />
              </GlassCard>

              {presentation.slides.map((slide, i) => (
                <SlideCard key={slide.index} slide={slide} index={i} />
              ))}

              {presentation.sources.length > 0 && (
                <GlassCard>
                  <h3 className="mb-4 flex items-center gap-2 font-medium text-white">
                    <Sparkles className="h-4 w-4 text-indigo-400" />
                    Sources &amp; Citations
                  </h3>
                  <ul className="space-y-3">
                    {presentation.sources.map((s) => (
                      <li key={s.url} className="rounded-lg border border-slate-800 bg-slate-900/40 p-3">
                        <a href={s.url} target="_blank" rel="noreferrer" className="text-sm font-medium text-indigo-400 hover:underline">
                          {s.title}
                        </a>
                        <p className="mt-1 text-xs leading-relaxed text-slate-500">{s.snippet}</p>
                      </li>
                    ))}
                  </ul>
                </GlassCard>
              )}
            </>
          ) : outline ? (
            <motion.div className="flex flex-col gap-4">
              <GlassCard glow>
                <Badge variant="info" className="mb-3">AI outline (Gemini)</Badge>
                <h2 className="text-xl font-semibold text-white">{outline.title}</h2>
                {running && (
                  <p className="mt-2 flex items-center gap-2 text-sm text-slate-400">
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Building full slides with the 6-agent pipeline…
                  </p>
                )}
              </GlassCard>
              <GlassCard>
                <h3 className="mb-3 font-medium text-white">Agenda</h3>
                <ol className="list-decimal space-y-2 pl-5 text-sm text-slate-300">
                  {outline.agenda.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ol>
              </GlassCard>
              <GlassCard>
                <h3 className="mb-3 font-medium text-white">Key points</h3>
                <ul className="space-y-2 text-sm text-slate-300">
                  {outline.key_points.map((p) => (
                    <li key={p} className="flex gap-2">
                      <span className="text-indigo-400">•</span>
                      <span>{p}</span>
                    </li>
                  ))}
                </ul>
              </GlassCard>
              <GlassCard>
                <h3 className="mb-2 font-medium text-white">Conclusion</h3>
                <p className="text-sm leading-relaxed text-slate-300">{outline.conclusion}</p>
              </GlassCard>
              {outline.references.length > 0 && (
                <GlassCard>
                  <h3 className="mb-3 font-medium text-white">References</h3>
                  <ul className="space-y-2 text-sm text-slate-400">
                    {outline.references.map((ref) => (
                      <li key={ref}>{ref}</li>
                    ))}
                  </ul>
                </GlassCard>
              )}
            </motion.div>
          ) : (
            <GlassCard className="flex min-h-[320px] flex-1 flex-col items-center justify-center text-center">
              <div className="mb-4 rounded-full bg-indigo-500/10 p-5">
                <Sparkles className="h-10 w-10 text-indigo-400" />
              </div>
              <h3 className="text-lg font-medium text-slate-200">Ready to research</h3>
              <p className="mt-2 max-w-md text-sm text-slate-500">
                Enter a topic, pick a mode and theme, then generate. Slide previews, charts, and speaker notes appear here.
              </p>
            </GlassCard>
          )}
        </section>
      </div>
    </motion.div>
  )
}
