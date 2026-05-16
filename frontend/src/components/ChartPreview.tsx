import { motion } from 'framer-motion'
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type { ChartSpec } from '../lib/types'

export function ChartPreview({ chart }: { chart: ChartSpec }) {
  const data = chart.labels.map((label, i) => ({
    name: label,
    value: chart.values[i] ?? 0,
  }))

  return (
    <motion.div className="mt-4 h-48 w-full rounded-lg border border-slate-700/50 bg-slate-900/50 p-2">
      <p className="mb-2 text-xs font-medium text-slate-400">{chart.title}</p>
      <ResponsiveContainer width="100%" height="85%">
        {chart.chart_type === 'pie' ? (
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" fill="#6366f1" />
            <Tooltip />
          </PieChart>
        ) : chart.chart_type === 'line' ? (
          <LineChart data={data}>
            <CartesianGrid stroke="#334155" />
            <XAxis dataKey="name" stroke="#94a3b8" fontSize={10} />
            <YAxis stroke="#94a3b8" fontSize={10} />
            <Tooltip />
            <Line type="monotone" dataKey="value" stroke="#8b5cf6" strokeWidth={2} />
          </LineChart>
        ) : (
          <BarChart data={data}>
            <CartesianGrid stroke="#334155" />
            <XAxis dataKey="name" stroke="#94a3b8" fontSize={10} />
            <YAxis stroke="#94a3b8" fontSize={10} />
            <Tooltip />
            <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} />
          </BarChart>
        )}
      </ResponsiveContainer>
    </motion.div>
  )
}
