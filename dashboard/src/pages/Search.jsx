import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { Search as SearchIcon, Zap, Hash, Layers } from 'lucide-react'
import { api } from '../utils/api'
import GlowCard from '../components/common/GlowCard'
import StatusBadge from '../components/common/StatusBadge'

const MODES = [
  { id: 'hybrid', label: 'Hybrid', icon: Layers },
  { id: 'semantic', label: 'Semantic', icon: Zap },
  { id: 'keyword', label: 'Keyword', icon: Hash },
]

export default function Search() {
  const [query, setQuery] = useState('connection pool exhausted timeout')
  const [mode, setMode] = useState('hybrid')

  const { data, mutate, isPending } = useMutation({
    mutationFn: (body) => api.postSearch(body),
    onSuccess: () => {},
  })

  const handleSearch = (e) => {
    e?.preventDefault()
    mutate({ query, mode, top_k: 20 })
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h1 className="text-2xl font-bold text-sentinel-text font-sans">Semantic Log Search</h1>
        <p className="text-sm text-sentinel-muted mt-1">Hybrid search combining FAISS vectors + Elasticsearch BM25</p>
      </div>

      {/* Search bar */}
      <GlowCard glow="glow-accent" className="max-w-3xl">
        <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-3">
          <div className="relative flex-1">
            <SearchIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-sentinel-muted" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search logs semantically (e.g. 'connection timeout memory leak')"
              className="w-full pl-10 pr-4 py-3 bg-sentinel-bg border border-sentinel-border rounded-lg text-sentinel-text font-mono text-sm placeholder:text-sentinel-muted focus:border-sentinel-accent focus:outline-none focus:ring-1 focus:ring-sentinel-accent/30"
            />
          </div>
          <div className="flex gap-2">
            {MODES.map((m) => (
              <button
                key={m.id}
                type="button"
                onClick={() => setMode(m.id)}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg border text-sm font-medium transition-all ${
                  mode === m.id
                    ? 'bg-sentinel-accent/10 border-sentinel-accent/30 text-sentinel-accent'
                    : 'border-sentinel-border text-sentinel-muted hover:text-sentinel-text'
                }`}
              >
                <m.icon className="w-4 h-4" />
                {m.label}
              </button>
            ))}
            <button
              type="submit"
              disabled={isPending}
              className="px-6 py-2 bg-sentinel-accent hover:bg-sentinel-accent/90 text-white rounded-lg font-semibold text-sm transition-colors disabled:opacity-50"
            >
              {isPending ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>
      </GlowCard>

      {/* Results */}
      <GlowCard>
        <h3 className="text-sm font-semibold text-sentinel-text mb-4">
          Results {data && `(${data.total} found)`}
        </h3>
        {!data && !isPending && (
          <p className="text-sm text-sentinel-muted">Enter a query and click Search to find related logs.</p>
        )}
        {isPending && (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-16 skeleton rounded" />
            ))}
          </div>
        )}
        {data?.results?.length > 0 && (
          <div className="space-y-3">
            {data.results.map((r, i) => (
              <motion.div
                key={r.log_id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.03 }}
                className="p-4 rounded-lg bg-sentinel-card/50 border border-sentinel-border hover:border-sentinel-accent/20 transition-colors"
              >
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[10px] font-mono text-sentinel-muted">{r.timestamp}</span>
                  <div className="flex items-center gap-2">
                    <StatusBadge severity={r.level === 'CRITICAL' ? 'CRITICAL' : r.level === 'ERROR' ? 'HIGH' : r.level === 'WARN' ? 'MEDIUM' : 'LOW'} />
                    <span className="text-[10px] font-mono text-sentinel-cyan">{r.service}</span>
                    <span className="text-[10px] font-mono text-sentinel-accent">{(r.score * 100).toFixed(1)}%</span>
                  </div>
                </div>
                <p className="text-sm font-mono text-sentinel-text">{r.message}</p>
              </motion.div>
            ))}
          </div>
        )}
      </GlowCard>
    </motion.div>
  )
}
