import { useEffect, useState } from 'react'
import { Wifi, WifiOff } from 'lucide-react'
import { getHealth } from '../lib/api'

export function TopBar() {
  const [status, setStatus] = useState<{ ok: boolean; detail: string } | null>(null)

  useEffect(() => {
    getHealth()
      .then((h) =>
        setStatus({
          ok: h.status === 'ok',
          detail: `${h.database} · ${h.queue} · ${h.worker_mode}`,
        }),
      )
      .catch(() => setStatus({ ok: false, detail: 'unreachable' }))
  }, [])

  return (
    <div className="flex h-12 shrink-0 items-center justify-end border-b border-slate-800/80 px-6">
      <div className="flex items-center gap-2 text-xs text-slate-500" title={status?.detail}>
        {status === null ? (
          <span className="h-2 w-2 animate-pulse rounded-full bg-slate-600" />
        ) : status.ok ? (
          <>
            <Wifi className="h-3.5 w-3.5 text-emerald-400" />
            <span className="text-emerald-400/90">API online</span>
          </>
        ) : (
          <>
            <WifiOff className="h-3.5 w-3.5 text-red-400" />
            <span className="text-red-400/90">API offline</span>
          </>
        )}
      </div>
    </div>
  )
}
