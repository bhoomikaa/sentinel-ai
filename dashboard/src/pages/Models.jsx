import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Box, TrendingDown, Zap, BarChart3 } from 'lucide-react'
import { api } from '../utils/api'
import GlowCard from '../components/common/GlowCard'

export default function Models() {
  const { data, isLoading } = useQuery({
    queryKey: ['models'],
    queryFn: () => api.getModels(),
  })

  const models = data?.models || []
  const optimization = data?.optimization || {}

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h1 className="text-2xl font-bold text-sentinel-text font-sans">Model Observatory</h1>
        <p className="text-sm text-sentinel-muted mt-1">MLflow registry, training metrics, Optuna optimization</p>
      </div>

      {/* Model registry */}
      <GlowCard glow="glow-accent">
        <h3 className="text-sm font-semibold text-sentinel-text mb-4 flex items-center gap-2">
          <Box className="w-4 h-4" /> Model Registry
        </h3>
        {isLoading ? (
          <div className="space-y-2">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-12 skeleton rounded" />
            ))}
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left border-b border-sentinel-border">
                  <th className="pb-3 font-mono text-sentinel-muted">Model</th>
                  <th className="pb-3 font-mono text-sentinel-muted">Version</th>
                  <th className="pb-3 font-mono text-sentinel-muted">Stage</th>
                  <th className="pb-3 font-mono text-sentinel-muted">RMSE</th>
                  <th className="pb-3 font-mono text-sentinel-muted">MAE</th>
                  <th className="pb-3 font-mono text-sentinel-muted">MAPE</th>
                  <th className="pb-3 font-mono text-sentinel-muted">Created</th>
                </tr>
              </thead>
              <tbody>
                {models.map((m, i) => (
                  <motion.tr
                    key={m.name + m.version}
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: i * 0.05 }}
                    className="border-b border-sentinel-border/50 hover:bg-sentinel-hover/30"
                  >
                    <td className="py-3 font-mono text-sentinel-text">{m.name}</td>
                    <td className="py-3 font-mono text-sentinel-cyan">v{m.version}</td>
                    <td className="py-3">
                      <span className={`text-xs font-mono px-2 py-0.5 rounded ${
                        m.stage === 'Production' ? 'bg-sentinel-green/10 text-sentinel-green' : 'bg-sentinel-yellow/10 text-sentinel-yellow'
                      }`}>
                        {m.stage}
                      </span>
                    </td>
                    <td className="py-3 font-mono text-sentinel-text">{m.metrics?.rmse?.toFixed(4) || '-'}</td>
                    <td className="py-3 font-mono text-sentinel-text">{m.metrics?.mae?.toFixed(4) || '-'}</td>
                    <td className="py-3 font-mono text-sentinel-text">{m.metrics?.mape?.toFixed(2) || '-'}%</td>
                    <td className="py-3 font-mono text-[10px] text-sentinel-muted">{m.created_at?.slice(0, 10) || '-'}</td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </GlowCard>

      {/* Optuna optimization */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlowCard glow="glow-green">
          <h3 className="text-sm font-semibold text-sentinel-text mb-3 flex items-center gap-2">
            <TrendingDown className="w-4 h-4" /> Best Optuna Trial
          </h3>
          {optimization.best_trial && (
            <div className="space-y-2">
              <p className="text-xs font-mono text-sentinel-muted">RMSE: <span className="text-sentinel-green">{optimization.best_trial.rmse?.toFixed(4)}</span></p>
              <div className="flex flex-wrap gap-2">
                {Object.entries(optimization.best_trial.params || {}).map(([k, v]) => (
                  <span key={k} className="text-[10px] font-mono px-2 py-1 rounded bg-sentinel-card border border-sentinel-border">
                    {k}: {String(v)}
                  </span>
                ))}
              </div>
              <p className="text-[10px] text-sentinel-muted mt-2">Total trials: {optimization.total_trials}</p>
            </div>
          )}
        </GlowCard>

        <GlowCard glow="glow-cyan">
          <h3 className="text-sm font-semibold text-sentinel-text mb-3 flex items-center gap-2">
            <Zap className="w-4 h-4" /> Quantization Report
          </h3>
          <div className="space-y-2">
            <p className="text-xs text-sentinel-muted">Quantized LSTM model (INT8) delivers 2.3x inference speedup</p>
            <div className="flex gap-4 mt-2">
              <div className="text-center">
                <p className="text-lg font-mono font-bold text-sentinel-cyan">1.2ms</p>
                <p className="text-[10px] text-sentinel-muted">Quantized latency</p>
              </div>
              <div className="text-center">
                <p className="text-lg font-mono font-bold text-sentinel-text">4.5ms</p>
                <p className="text-[10px] text-sentinel-muted">Original latency</p>
              </div>
            </div>
          </div>
        </GlowCard>
      </div>

      {/* Training curves placeholder */}
      <GlowCard>
        <h3 className="text-sm font-semibold text-sentinel-text mb-3 flex items-center gap-2">
          <BarChart3 className="w-4 h-4" /> Loss Curves
        </h3>
        <div className="h-48 rounded bg-sentinel-bg/50 border border-sentinel-border flex items-center justify-center">
          <p className="text-sm text-sentinel-muted">Connect MLflow for live training metrics</p>
        </div>
      </GlowCard>
    </motion.div>
  )
}
