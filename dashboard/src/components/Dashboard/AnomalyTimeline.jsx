import { motion } from 'framer-motion'
import GlowCard from '../common/GlowCard'
import StatusBadge from '../common/StatusBadge'
import { timeAgo, severityColor } from '../../utils/formatters'

const anomalies = [
  { id: 'ANM-1007', service: 'auth-service', metric: 'latency_ms', severity: 'CRITICAL', time: new Date(Date.now() - 120000).toISOString(), score: 7.2 },
  { id: 'ANM-1006', service: 'api-gateway', metric: 'error_rate', severity: 'HIGH', time: new Date(Date.now() - 480000).toISOString(), score: 5.1 },
  { id: 'ANM-1005', service: 'payment-service', metric: 'cpu', severity: 'HIGH', time: new Date(Date.now() - 900000).toISOString(), score: 4.8 },
  { id: 'ANM-1004', service: 'user-service', metric: 'memory', severity: 'MEDIUM', time: new Date(Date.now() - 1800000).toISOString(), score: 2.9 },
  { id: 'ANM-1003', service: 'search-service', metric: 'latency_ms', severity: 'LOW', time: new Date(Date.now() - 3600000).toISOString(), score: 1.7 },
  { id: 'ANM-1002', service: 'order-service', metric: 'disk_io', severity: 'MEDIUM', time: new Date(Date.now() - 5400000).toISOString(), score: 2.4 },
  { id: 'ANM-1001', service: 'cache-service', metric: 'memory', severity: 'HIGH', time: new Date(Date.now() - 7200000).toISOString(), score: 5.5 },
]

export default function AnomalyTimeline() {
  return (
    <GlowCard className="col-span-1">
      <h3 className="text-sm font-semibold text-sentinel-text mb-3">Anomaly Timeline</h3>
      <div className="space-y-2 max-h-[260px] overflow-y-auto pr-1">
        {anomalies.map((a, i) => {
          const colors = severityColor(a.severity)
          return (
            <motion.div
              key={a.id}
              initial={{ opacity: 0, x: -10 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
              className="flex items-center gap-3 py-2 px-3 rounded-lg hover:bg-sentinel-hover transition-colors cursor-pointer group"
            >
              <div className={`w-2 h-2 rounded-full shrink-0 ${colors.text.replace('text-', 'bg-')}`} />
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono font-semibold text-sentinel-text truncate">
                    {a.service}
                  </span>
                  <StatusBadge severity={a.severity} />
                </div>
                <p className="text-[10px] font-mono text-sentinel-muted mt-0.5">
                  {a.metric} — score {a.score.toFixed(1)}
                </p>
              </div>
              <span className="text-[10px] font-mono text-sentinel-muted shrink-0">
                {timeAgo(a.time)}
              </span>
            </motion.div>
          )
        })}
      </div>
    </GlowCard>
  )
}
