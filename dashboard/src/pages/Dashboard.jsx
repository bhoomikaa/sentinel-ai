import { motion } from 'framer-motion'
import MetricCards from '../components/Dashboard/MetricCards'
import ForecastChart from '../components/Dashboard/ForecastChart'
import AnomalyTimeline from '../components/Dashboard/AnomalyTimeline'
import SeverityHeatmap from '../components/Dashboard/SeverityHeatmap'

export default function Dashboard() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h1 className="text-2xl font-bold text-sentinel-text font-sans">Overview Dashboard</h1>
        <p className="text-sm text-sentinel-muted mt-1">Real-time infrastructure monitoring with anomaly detection</p>
      </div>

      <MetricCards />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <ForecastChart />
        <AnomalyTimeline />
      </div>

      <SeverityHeatmap />
    </motion.div>
  )
}
