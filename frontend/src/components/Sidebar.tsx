import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import { LayoutDashboard, Home, History, Microscope, Sparkles } from 'lucide-react'
import { cn } from '../lib/utils'

const links = [
  { to: '/', label: 'Home', icon: Home },
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/workspace', label: 'Research Workspace', icon: Microscope },
  { to: '/history', label: 'Presentation History', icon: History },
]

export function Sidebar() {
  return (
    <aside className="glass flex h-full w-64 flex-col border-r border-slate-800/80 p-4">
      <div className="flex items-center gap-2 px-2">
        <motion.div
          className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-500/20"
          whileHover={{ scale: 1.05 }}
        >
          <Sparkles className="h-5 w-5 text-indigo-400" />
        </motion.div>
        <div>
          <p className="text-sm font-semibold text-white">Research Copilot</p>
          <p className="text-xs text-slate-500">Presentation Intelligence</p>
        </div>
      </div>
      <nav className="mt-8 flex flex-1 flex-col gap-1">
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 rounded-lg border-l-2 px-3 py-2.5 text-sm transition',
                isActive
                  ? 'border-indigo-500 bg-indigo-500/20 text-indigo-300'
                  : 'border-transparent text-slate-400 hover:bg-slate-800/50 hover:text-slate-200',
              )
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>
      <p className="border-t border-slate-800/80 pt-4 text-xs text-slate-600">6-agent autonomous pipeline</p>
    </aside>
  )
}
