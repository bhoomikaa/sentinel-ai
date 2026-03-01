import { useMemo, useState } from 'react'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine,
} from 'recharts'
import GlowCard from '../common/GlowCard'

const METRICS = ['cpu', 'memory', 'latency_ms', 'error_rate']

function generateData(metric) {
  const n = 120
  const data = []
  const now = Date.now()
  const forecastStart = 80

  for (let i = 0; i < n; i++) {
    const t = i / 10
    let actual, predicted
    const base = metric === 'cpu' ? 45 : metric === 'memory' ? 60 : metric === 'latency_ms' ? 25 : 1.5

    actual = base + 15 * Math.sin(t * Math.PI / 6) + (Math.random() - 0.5) * 8
    predicted = base + 15 * Math.sin(t * Math.PI / 6) + (Math.random() - 0.5) * 2

    // Inject anomaly
    if (i >= 55 && i <= 65) {
      actual += 25 + Math.random() * 10
    }

    const entry = {
      time: new Date(now - (n - i) * 60000).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false }),
      actual: i < forecastStart ? +actual.toFixed(1) : null,
      predicted: +predicted.toFixed(1),
      upper: +(predicted + 8 + Math.random() * 3).toFixed(1),
      lower: +(predicted - 8 - Math.random() * 3).toFixed(1),
    }

    // Anomaly zones
    if (i >= 55 && i <= 65) entry.anomaly = actual

    data.push(entry)
  }
  return data
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="bg-sentinel-surface border border-sentinel-border rounded-lg px-3 py-2 shadow-xl">
      <p className="text-xs font-mono text-sentinel-muted mb-1">{label}</p>
      {payload.map(p => (
        <p key={p.name} className="text-xs font-mono" style={{ color: p.color }}>
          {p.name}: {p.value?.toFixed(1)}
        </p>
      ))}
    </div>
  )
}

export default function ForecastChart() {
  const [metric, setMetric] = useState('cpu')
  const data = useMemo(() => generateData(metric), [metric])

  return (
    <GlowCard className="col-span-2" glow="glow-accent">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold text-sentinel-text">Actual vs Forecast</h3>
          <p className="text-xs text-sentinel-muted mt-0.5">Real-time metric prediction with anomaly bands</p>
        </div>
        <div className="flex gap-1">
          {METRICS.map(m => (
            <button
              key={m}
              onClick={() => setMetric(m)}
              className={`px-2 py-1 text-[10px] font-mono rounded-md border transition-all ${
                m === metric
                  ? 'bg-sentinel-accent/10 border-sentinel-accent/30 text-sentinel-accent'
                  : 'border-sentinel-border text-sentinel-muted hover:text-sentinel-text'
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <AreaChart data={data} margin={{ top: 5, right: 5, left: -10, bottom: 0 }}>
          <defs>
            <linearGradient id="colorActual" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
              <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
            </linearGradient>
            <linearGradient id="colorAnomaly" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#ef4444" stopOpacity={0.4} />
              <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1e1e2e" />
          <XAxis
            dataKey="time"
            tick={{ fontSize: 10, fill: '#6b6b80', fontFamily: 'JetBrains Mono' }}
            tickLine={false}
            axisLine={{ stroke: '#1e1e2e' }}
            interval={19}
          />
          <YAxis
            tick={{ fontSize: 10, fill: '#6b6b80', fontFamily: 'JetBrains Mono' }}
            tickLine={false}
            axisLine={false}
          />
          <Tooltip content={<CustomTooltip />} />

          {/* Confidence band */}
          <Area type="monotone" dataKey="upper" stroke="none" fill="#6366f1" fillOpacity={0.05} />
          <Area type="monotone" dataKey="lower" stroke="none" fill="#6366f1" fillOpacity={0.05} />

          {/* Predicted */}
          <Area
            type="monotone"
            dataKey="predicted"
            stroke="#6366f1"
            strokeWidth={1.5}
            strokeDasharray="4 4"
            fill="none"
            dot={false}
          />

          {/* Actual */}
          <Area
            type="monotone"
            dataKey="actual"
            stroke="#22d3ee"
            strokeWidth={2}
            fill="url(#colorActual)"
            dot={false}
          />

          {/* Anomaly overlay */}
          <Area
            type="monotone"
            dataKey="anomaly"
            stroke="#ef4444"
            strokeWidth={2}
            fill="url(#colorAnomaly)"
            dot={false}
          />
        </AreaChart>
      </ResponsiveContainer>
    </GlowCard>
  )
}
