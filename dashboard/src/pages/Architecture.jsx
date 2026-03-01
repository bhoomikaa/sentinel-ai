import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Database, MessageSquare, Sparkles, Cpu, Search, Layout } from 'lucide-react'
import { api } from '../utils/api'
import GlowCard from '../components/common/GlowCard'

const COMPONENTS = [
  { name: 'Data Generator', icon: MessageSquare, color: 'sentinel-green' },
  { name: 'Kafka Broker', icon: MessageSquare, color: 'sentinel-cyan' },
  { name: 'Spark Streaming', icon: Sparkles, color: 'sentinel-yellow' },
  { name: 'Cassandra', icon: Database, color: 'sentinel-accent' },
  { name: 'PyTorch Model', icon: Cpu, color: 'sentinel-orange' },
  { name: 'Anomaly Detector', icon: Layout, color: 'sentinel-red' },
  { name: 'FAISS / ES', icon: Search, color: 'sentinel-pink' },
]

export default function Architecture() {
  const { data } = useQuery({
    queryKey: ['pipeline'],
    queryFn: () => api.getPipeline(),
  })

  const components = data?.components || []
  const statusColor = (status) =>
    status === 'running' ? 'text-sentinel-green' : status === 'idle' ? 'text-sentinel-yellow' : 'text-sentinel-muted'

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h1 className="text-2xl font-bold text-sentinel-text font-sans">System Architecture</h1>
        <p className="text-sm text-sentinel-muted mt-1">Live pipeline view — data flow from ingestion to detection</p>
      </div>

      {/* Pipeline diagram */}
      <GlowCard glow="glow-accent" className="overflow-hidden">
        <h3 className="text-sm font-semibold text-sentinel-text mb-4">Data Flow</h3>
        <div className="flex flex-wrap items-center gap-4 py-4 overflow-x-auto">
          {['Generator', 'Kafka', 'Spark', 'Cassandra', 'Model', 'Detector', 'FAISS', 'Dashboard'].map((node, i) => (
            <div key={node} className="flex items-center shrink-0">
              <motion.div
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: i * 0.08 }}
                className="px-4 py-2 rounded-lg bg-sentinel-card border border-sentinel-border hover:border-sentinel-accent/30 transition-colors"
              >
                <span className="text-xs font-mono font-semibold text-sentinel-text">{node}</span>
              </motion.div>
              {i < 7 && (
                <motion.span
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: i * 0.08 + 0.1 }}
                  className="mx-2 text-sentinel-muted"
                >
                  →
                </motion.span>
              )}
            </div>
          ))}
        </div>
      </GlowCard>

      {/* Component status grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {(components.length ? components : COMPONENTS.map((c) => ({ name: c.name, status: 'running', throughput: '-' }))).map((comp, i) => {
          const IconComp = COMPONENTS.find((c) => c.name === comp.name)?.icon || Database
          return (
            <motion.div
              key={comp.name}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <GlowCard className="h-full">
                <div className="flex items-start justify-between">
                  <div className="flex items-center gap-2">
                    <div className="w-8 h-8 rounded-lg bg-sentinel-card flex items-center justify-center text-sentinel-accent">
                      <IconComp className="w-4 h-4" />
                    </div>
                    <div>
                      <p className="text-sm font-semibold text-sentinel-text">{comp.name}</p>
                      <p className={`text-[10px] font-mono ${statusColor(comp.status)}`}>
                        {comp.status || 'unknown'}
                      </p>
                    </div>
                  </div>
                  <span className="w-2 h-2 rounded-full bg-sentinel-green animate-pulse" />
                </div>
                {(comp.throughput || comp.lag !== undefined || comp.rows || comp.vectors) && (
                  <p className="text-[10px] font-mono text-sentinel-muted mt-2">
                    {comp.throughput && `${comp.throughput}`}
                    {comp.lag !== undefined && ` Lag: ${comp.lag}`}
                    {comp.rows && ` • ${comp.rows}`}
                    {comp.vectors && ` • ${comp.vectors}`}
                  </p>
                )}
              </GlowCard>
            </motion.div>
          )
        })}
      </div>
    </motion.div>
  )
}
