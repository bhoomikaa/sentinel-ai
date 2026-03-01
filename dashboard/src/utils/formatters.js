export function formatNumber(n, decimals = 1) {
  if (n >= 1e6) return (n / 1e6).toFixed(decimals) + 'M'
  if (n >= 1e3) return (n / 1e3).toFixed(decimals) + 'K'
  return typeof n === 'number' ? n.toFixed(decimals) : n
}

export function formatPercent(n) {
  return typeof n === 'number' ? n.toFixed(1) + '%' : n
}

export function formatMs(n) {
  if (n >= 1000) return (n / 1000).toFixed(1) + 's'
  return n.toFixed(0) + 'ms'
}

export function timeAgo(dateStr) {
  const d = new Date(dateStr)
  const diff = (Date.now() - d.getTime()) / 1000
  if (diff < 60) return `${Math.floor(diff)}s ago`
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`
  return `${Math.floor(diff / 86400)}d ago`
}

export function severityColor(severity) {
  const map = {
    LOW: { text: 'text-sentinel-green', bg: 'bg-sentinel-green/10', border: 'border-sentinel-green/30', glow: 'glow-green' },
    MEDIUM: { text: 'text-sentinel-yellow', bg: 'bg-sentinel-yellow/10', border: 'border-sentinel-yellow/30', glow: 'glow-yellow' },
    HIGH: { text: 'text-sentinel-orange', bg: 'bg-sentinel-orange/10', border: 'border-sentinel-orange/30', glow: 'glow-orange' },
    CRITICAL: { text: 'text-sentinel-red', bg: 'bg-sentinel-red/10', border: 'border-sentinel-red/30', glow: 'glow-red' },
  }
  return map[severity] || map.LOW
}
