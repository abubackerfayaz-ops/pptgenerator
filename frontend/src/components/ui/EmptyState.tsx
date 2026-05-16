import { motion } from 'framer-motion'
import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'
import { GlassCard } from '../GlassCard'

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
}: {
  icon: LucideIcon
  title: string
  description: string
  action?: ReactNode
}) {
  return (
    <GlassCard className="flex flex-col items-center py-14 text-center">
      <motion.div
        className="mb-4 rounded-full bg-slate-800/80 p-4"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
      >
        <Icon className="h-10 w-10 text-slate-500" />
      </motion.div>
      <h3 className="text-lg font-medium text-slate-200">{title}</h3>
      <p className="mt-2 max-w-sm text-sm text-slate-500">{description}</p>
      {action && <motion.div className="mt-6">{action}</motion.div>}
    </GlassCard>
  )
}
