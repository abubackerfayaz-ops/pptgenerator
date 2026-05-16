import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { ArrowRight, BarChart3, Bot, FileText, Shield, Zap } from 'lucide-react'
import { GlassCard } from '../components/GlassCard'

const features = [
  { icon: Bot, title: 'Multi-Agent Pipeline', desc: 'Six specialized agents research, plan, and review your deck.' },
  { icon: BarChart3, title: 'Auto Charts', desc: 'Data visualizations embedded in slides when trends are detected.' },
  { icon: FileText, title: 'Speaker Notes', desc: 'Per-slide notes, speaking points, and timing estimates.' },
  { icon: Shield, title: 'Source Verification', desc: 'Citations and reviewer flags for responsible AI output.' },
]

const pipeline = ['Research', 'Summarize', 'Plan Slides', 'Visuals', 'Speaker Notes', 'Review', 'Export']

export function Home() {
  return (
    <div className="flex-1 overflow-y-auto p-8">
      <motion.section
        className="relative mb-10 overflow-hidden rounded-2xl border border-indigo-500/20 bg-gradient-to-br from-indigo-950/80 via-slate-900 to-slate-950 p-10 glow"
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
      >
        <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-indigo-500/10 blur-3xl" />
        <p className="text-sm font-medium uppercase tracking-wider text-indigo-400">Placement-Level AI Platform</p>
        <h1 className="mt-3 max-w-2xl text-4xl font-bold leading-tight text-white">
          Autonomous Multi-Agent Research &amp; Presentation Intelligence
        </h1>
        <p className="mt-4 max-w-xl text-slate-400">
          Research topics, verify sources, generate structured PowerPoint decks with charts and speaker notes — export-ready in minutes.
        </p>
        <Link to="/workspace" className="btn-primary mt-6">
          Start Research <ArrowRight className="h-4 w-4" />
        </Link>
      </motion.section>

      <GlassCard className="mb-8">
        <div className="mb-4 flex items-center gap-2">
          <Zap className="h-5 w-5 text-amber-400" />
          <h2 className="font-semibold text-white">Agent Pipeline</h2>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {pipeline.map((step, i) => (
            <span key={step} className="flex items-center gap-2">
              <span className="rounded-lg bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-300">{step}</span>
              {i < pipeline.length - 1 && <span className="text-slate-600">→</span>}
            </span>
          ))}
        </div>
      </GlassCard>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {features.map((f, i) => (
          <motion.div
            key={f.title}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08 }}
          >
            <GlassCard className="h-full hover:border-indigo-500/30 transition-colors">
              <f.icon className="mb-3 h-8 w-8 text-indigo-400" />
              <h3 className="font-semibold text-white">{f.title}</h3>
              <p className="mt-1 text-sm text-slate-400">{f.desc}</p>
            </GlassCard>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
