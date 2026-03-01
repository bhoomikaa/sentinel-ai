import { useMemo } from 'react'
import { motion } from 'framer-motion'
import GlowCard from '../common/GlowCard'

const SERVICES = ['api-gateway', 'auth-service', 'user-service', 'order-service', 'payment-service', 'search-service']
const HOURS = Array.from({ length: 24 }, (_, i) => `${String(i).padStart(2, '0')}:00`)

function getColor(intensity) {
  if (intensity === 0) return 'bg-sentinel-border/30'
  if (intensity <= 0.2) return 'bg-sentinel-green/30'
  if (intensity <= 0.4) return 'bg-sentinel-yellow/40'
  if (intensity <= 0.6) return 'bg-sentinel-orange/50'
  if (intensity <= 0.8) return 'bg-sentinel-red/50'
  return 'bg-sentinel-red/80'
}

export default function SeverityHeatmap() {
  const data = useMemo(() => {
    return SERVICES.map(service =>
      HOURS.map(() => {
        const r = Math.random()
        return r > 0.7 ? Math.random() : r > 0.5 ? Math.random() * 0.3 : 0
      })
    )
  }, [])

  return (
    <GlowCard>
      <h3 className="text-sm font-semibold text-sentinel-text mb-3">Anomaly Heatmap</h3>
      <div className="overflow-x-auto">
        <div className="min-w-[600px]">
          {/* Hour labels */}
          <div className="flex ml-[100px] mb-1">
            {HOURS.filter((_, i) => i % 3 === 0).map(h => (
              <span key={h} className="text-[8px] font-mono text-sentinel-muted" style={{ width: `${100/8}%` }}>
                {h}
              </span>
            ))}
          </div>

          {/* Heatmap rows */}
          {SERVICES.map((service, si) => (
            <div key={service} className="flex items-center gap-1 mb-0.5">
              <span className="w-[96px] text-[10px] font-mono text-sentinel-muted text-right pr-2 truncate shrink-0">
                {service}
              </span>
              <div className="flex flex-1 gap-px">
                {data[si].map((intensity, hi) => (
                  <motion.div
                    key={hi}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: si * 0.02 + hi * 0.005 }}
                    className={`flex-1 h-4 rounded-sm ${getColor(intensity)} transition-all hover:ring-1 hover:ring-sentinel-accent/50 cursor-crosshair`}
                    title={`${service} at ${HOURS[hi]}: ${(intensity * 100).toFixed(0)}%`}
                  />
                ))}
              </div>
            </div>
          ))}

          {/* Legend */}
          <div className="flex items-center gap-2 mt-3 ml-[100px]">
            <span className="text-[9px] font-mono text-sentinel-muted">Normal</span>
            {['bg-sentinel-border/30', 'bg-sentinel-green/30', 'bg-sentinel-yellow/40', 'bg-sentinel-orange/50', 'bg-sentinel-red/50', 'bg-sentinel-red/80'].map((c, i) => (
              <div key={i} className={`w-4 h-2.5 rounded-sm ${c}`} />
            ))}
            <span className="text-[9px] font-mono text-sentinel-muted">Critical</span>
          </div>
        </div>
      </div>
    </GlowCard>
  )
}
