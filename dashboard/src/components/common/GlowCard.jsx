import { motion } from 'framer-motion'
import clsx from 'clsx'

export default function GlowCard({ children, className, glow, animate = true, ...props }) {
  const Comp = animate ? motion.div : 'div'
  const animProps = animate
    ? {
        initial: { opacity: 0, y: 12 },
        animate: { opacity: 1, y: 0 },
        transition: { duration: 0.4 },
        whileHover: { y: -2, transition: { duration: 0.2 } },
      }
    : {}

  return (
    <Comp
      className={clsx(
        'bg-sentinel-card border border-sentinel-border rounded-xl p-4 transition-all duration-300',
        glow,
        className
      )}
      {...animProps}
      {...props}
    >
      {children}
    </Comp>
  )
}
