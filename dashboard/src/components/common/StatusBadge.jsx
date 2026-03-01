import clsx from 'clsx'
import { severityColor } from '../../utils/formatters'

export default function StatusBadge({ severity, size = 'sm' }) {
  const colors = severityColor(severity)
  return (
    <span
      className={clsx(
        'inline-flex items-center font-mono font-semibold rounded-md border',
        colors.text,
        colors.bg,
        colors.border,
        size === 'sm' && 'text-[10px] px-1.5 py-0.5',
        size === 'md' && 'text-xs px-2 py-1',
      )}
    >
      {severity}
    </span>
  )
}
