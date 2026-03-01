import { useState, useEffect } from 'react'
import { Bell, Activity } from 'lucide-react'

export default function TopBar() {
  const [time, setTime] = useState(new Date())
  const [anomalyCount] = useState(7)

  useEffect(() => {
    const id = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(id)
  }, [])

  return (
    <header className="h-14 bg-sentinel-surface border-b border-sentinel-border flex items-center justify-between px-6 shrink-0">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <Activity className="w-4 h-4 text-sentinel-green" />
          <span className="text-xs font-mono text-sentinel-muted">
            <span className="text-sentinel-green">6</span> servers monitored
          </span>
        </div>
        <div className="w-px h-4 bg-sentinel-border" />
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-sentinel-green animate-pulse-glow" />
          <span className="text-xs font-mono text-sentinel-muted">Pipeline Active</span>
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="relative">
          <Bell className="w-4 h-4 text-sentinel-muted hover:text-sentinel-text cursor-pointer transition-colors" />
          {anomalyCount > 0 && (
            <span className="absolute -top-1 -right-1 w-3.5 h-3.5 bg-sentinel-red rounded-full flex items-center justify-center text-[8px] font-bold text-white">
              {anomalyCount}
            </span>
          )}
        </div>
        <span className="text-xs font-mono text-sentinel-muted tabular-nums">
          {time.toLocaleTimeString('en-US', { hour12: false })}
        </span>
      </div>
    </header>
  )
}
