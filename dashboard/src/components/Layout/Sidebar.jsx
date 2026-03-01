import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  LayoutDashboard, Search, GitBranch, Boxes, Network, Shield,
} from 'lucide-react'
import clsx from 'clsx'

const links = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/root-cause', icon: GitBranch, label: 'Root Cause' },
  { to: '/search', icon: Search, label: 'Search' },
  { to: '/models', icon: Boxes, label: 'Models' },
  { to: '/architecture', icon: Network, label: 'Architecture' },
]

export default function Sidebar() {
  return (
    <nav className="w-[220px] bg-sentinel-surface border-r border-sentinel-border flex flex-col shrink-0">
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-sentinel-border">
        <div className="relative">
          <Shield className="w-8 h-8 text-sentinel-accent" />
          <div className="absolute inset-0 w-8 h-8 bg-sentinel-accent/20 rounded-full blur-md" />
        </div>
        <div>
          <h1 className="text-sm font-bold tracking-wider text-sentinel-text">SENTINEL</h1>
          <p className="text-[10px] font-mono text-sentinel-muted tracking-widest">AI PLATFORM</p>
        </div>
      </div>

      {/* Nav Links */}
      <div className="flex-1 py-4 px-3 space-y-1">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-all duration-200',
                isActive
                  ? 'bg-sentinel-accent/10 text-sentinel-accent border border-sentinel-accent/20'
                  : 'text-sentinel-muted hover:text-sentinel-text hover:bg-sentinel-hover border border-transparent'
              )
            }
          >
            {({ isActive }) => (
              <>
                <Icon className="w-4 h-4" />
                <span className="font-medium">{label}</span>
                {isActive && (
                  <motion.div
                    layoutId="sidebar-indicator"
                    className="ml-auto w-1.5 h-1.5 rounded-full bg-sentinel-accent"
                    transition={{ type: 'spring', stiffness: 500, damping: 30 }}
                  />
                )}
              </>
            )}
          </NavLink>
        ))}
      </div>

      {/* Status */}
      <div className="px-4 py-4 border-t border-sentinel-border">
        <div className="flex items-center gap-2 text-xs text-sentinel-muted">
          <span className="w-2 h-2 rounded-full bg-sentinel-green animate-pulse" />
          <span className="font-mono">System Operational</span>
        </div>
        <p className="text-[10px] font-mono text-sentinel-muted/60 mt-1">v1.0.0 — 6 services</p>
      </div>
    </nav>
  )
}
