import { useMemo } from 'react'

export default function Sparkline({ data = [], width = 80, height = 24, color = '#6366f1', fill = false }) {
  const path = useMemo(() => {
    if (data.length < 2) return ''
    const min = Math.min(...data)
    const max = Math.max(...data)
    const range = max - min || 1
    const step = width / (data.length - 1)

    const points = data.map((v, i) => {
      const x = i * step
      const y = height - ((v - min) / range) * height
      return `${x},${y}`
    })

    const linePath = `M${points.join(' L')}`
    if (!fill) return linePath

    return `${linePath} L${width},${height} L0,${height} Z`
  }, [data, width, height, fill])

  if (data.length < 2) return null

  return (
    <svg width={width} height={height} className="overflow-visible">
      {fill && (
        <path d={path} fill={color} opacity={0.1} />
      )}
      <path
        d={path.replace(/ L\d+,\d+ L0,\d+ Z$/, '')}
        fill="none"
        stroke={color}
        strokeWidth={1.5}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}
