import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { GitBranch, AlertTriangle, Lightbulb, ArrowRight } from 'lucide-react'
import { api } from '../utils/api'
import GlowCard from '../components/common/GlowCard'
import StatusBadge from '../components/common/StatusBadge'

const causalChainExample = [
  { service: 'auth-service', metric: 'latency_ms', time_offset: -180, severity: 'HIGH' },
  { service: 'api-gateway', metric: 'error_rate', time_offset: 0, severity: 'CRITICAL' },
  { service: 'user-service', metric: 'latency_ms', time_offset: 30, severity: 'MEDIUM' },
]

export default function RootCause() {
  const [selectedId, setSelectedId] = useState('ANM-1007')
  const { data: rootCause, isLoading } = useQuery({
    queryKey: ['rootCause', selectedId],
    queryFn: () => api.getRootCause(selectedId),
    enabled: !!selectedId,
  })

  const { data: anomalies } = useQuery({
    queryKey: ['anomalies'],
    queryFn: () => api.getAnomalies({ limit: 20 }),
  })

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h1 className="text-2xl font-bold text-sentinel-text font-sans">Root-Cause Analysis</h1>
        <p className="text-sm text-sentinel-muted mt-1">Causal chains, similar incidents, and recommended actions</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Anomaly selector */}
        <GlowCard className="lg:col-span-1">
          <h3 className="text-sm font-semibold text-sentinel-text mb-3 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" /> Select Anomaly
          </h3>
          <div className="space-y-1 max-h-[320px] overflow-y-auto">
            {(anomalies?.anomalies || []).slice(0, 12).map((a) => (
              <button
                key={a.id}
                onClick={() => setSelectedId(a.id)}
                className={`w-full text-left px-3 py-2 rounded-lg transition-all ${
                  selectedId === a.id
                    ? 'bg-sentinel-accent/10 border border-sentinel-accent/30'
                    : 'hover:bg-sentinel-hover border border-transparent'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono font-semibold">{a.service}</span>
                  <StatusBadge severity={a.severity} />
                </div>
                <p className="text-[10px] text-sentinel-muted mt-0.5 truncate">{a.description}</p>
              </button>
            ))}
          </div>
        </GlowCard>

        {/* Causal chain */}
        <GlowCard className="lg:col-span-2" glow="glow-accent">
          <h3 className="text-sm font-semibold text-sentinel-text mb-4 flex items-center gap-2">
            <GitBranch className="w-4 h-4" /> Causal Chain
          </h3>
          {isLoading ? (
            <div className="h-24 skeleton rounded" />
          ) : (
            <div className="flex items-center gap-2 overflow-x-auto pb-2">
              {(rootCause?.root_cause?.causal_chain || causalChainExample).map((node, i) => (
                <div key={i} className="flex items-center shrink-0">
                  <div className="px-4 py-2 rounded-lg bg-sentinel-card border border-sentinel-border">
                    <span className="text-xs font-mono font-semibold block">{node.service}</span>
                    <span className="text-[10px] text-sentinel-muted">{node.metric}</span>
                    <StatusBadge severity={node.severity} />
                  </div>
                  {i < (rootCause?.root_cause?.causal_chain || causalChainExample).length - 1 && (
                    <ArrowRight className="w-4 h-4 text-sentinel-muted mx-1 shrink-0" />
                  )}
                </div>
              ))}
            </div>
          )}
          {rootCause?.root_cause && (
            <p className="text-xs text-sentinel-muted mt-3">
              Probable cause: <span className="text-sentinel-text">{rootCause.root_cause.probable_cause}</span>
              {' '}(confidence: {(rootCause.root_cause.confidence * 100).toFixed(0)}%)
            </p>
          )}
        </GlowCard>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Similar incidents */}
        <GlowCard>
          <h3 className="text-sm font-semibold text-sentinel-text mb-3">Similar Past Incidents</h3>
          <div className="space-y-2">
            {(rootCause?.root_cause?.similar_incidents || [
              { id: 'INC-847', date: '2024-01-15', similarity: 0.89, resolution: 'Scaled auth-service replicas' },
              { id: 'INC-623', date: '2023-11-02', similarity: 0.76, resolution: 'Fixed connection pool leak' },
            ]).map((inc, i) => (
              <div key={i} className="px-3 py-2 rounded-lg bg-sentinel-card/50 border border-sentinel-border">
                <div className="flex justify-between items-center">
                  <span className="text-xs font-mono font-semibold">{inc.id}</span>
                  <span className="text-[10px] text-sentinel-cyan font-mono">{(inc.similarity * 100).toFixed(0)}% match</span>
                </div>
                <p className="text-[10px] text-sentinel-muted mt-1">{inc.resolution}</p>
              </div>
            ))}
          </div>
        </GlowCard>

        {/* Recommendations */}
        <GlowCard glow="glow-green">
          <h3 className="text-sm font-semibold text-sentinel-text mb-3 flex items-center gap-2">
            <Lightbulb className="w-4 h-4 text-sentinel-green" /> Recommended Actions
          </h3>
          <ul className="space-y-2">
            {(rootCause?.root_cause?.recommendations || [
              'Scale auth-service horizontally (add 2 replicas)',
              'Increase connection pool size from 50 to 100',
              'Add circuit breaker between api-gateway and auth-service',
            ]).map((rec, i) => (
              <li key={i} className="flex gap-2 text-xs text-sentinel-text">
                <span className="text-sentinel-green shrink-0">•</span>
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </GlowCard>
      </div>
    </motion.div>
  )
}
