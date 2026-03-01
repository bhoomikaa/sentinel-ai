import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { AlertTriangle, Target, Timer, Server } from 'lucide-react'
import GlowCard from '../common/GlowCard'
import Sparkline from '../common/Sparkline'

const cards = [
  {
    label: 'Active Anomalies',
    icon: AlertTriangle,
    value: 7,
    trend: [3, 5, 4, 7, 6, 8, 7],
    color: '#ef4444',
    glow: 'glow-red',
    suffix: '',
  },
  {
    label: 'Forecast Accuracy',
    icon: Target,
    value: 96.2,
    trend: [94.1, 95.3, 95.8, 96.0, 96.2, 95.9, 96.2],
    color: '#10b981',
    glow: 'glow-green',
    suffix: '%',
  },
  {
    label: 'Detection Latency',
    icon: Timer,
    value: 4.5,
    trend: [5.2, 4.8, 4.6, 4.5, 4.7, 4.3, 4.5],
    color: '#22d3ee',
    glow: 'glow-cyan',
    suffix: 'ms',
  },
  {
    label: 'Services Affected',
    icon: Server,
    value: 3,
    trend: [1, 2, 2, 3, 2, 3, 3],
    color: '#f59e0b',
    glow: 'glow-yellow',
    suffix: '/6',
  },
]

function AnimatedNumber({ value, suffix }) {
  const [display, setDisplay] = useState(value)
  useEffect(() => {
    const step = (value - display) / 10
    if (Math.abs(step) < 0.01) { setDisplay(value); return }
    const id = setTimeout(() => setDisplay(d => d + step), 30)
    return () => clearTimeout(id)
  }, [value])

  return (
    <span className="font-mono text-2xl font-bold tabular-nums">
      {typeof value === 'number' && value % 1 !== 0 ? display.toFixed(1) : Math.round(display)}
      <span className="text-sm text-sentinel-muted ml-0.5">{suffix}</span>
    </span>
  )
}

export default function MetricCards() {
  return (
    <div className="grid grid-cols-4 gap-4">
      {cards.map((card, i) => (
        <GlowCard key={card.label} glow={card.glow}>
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-xs font-medium text-sentinel-muted uppercase tracking-wider">
                {card.label}
              </span>
              <card.icon className="w-4 h-4" style={{ color: card.color }} />
            </div>
            <div className="flex items-end justify-between">
              <AnimatedNumber value={card.value} suffix={card.suffix} />
              <Sparkline data={card.trend} color={card.color} width={70} height={20} fill />
            </div>
          </motion.div>
        </GlowCard>
      ))}
    </div>
  )
}
