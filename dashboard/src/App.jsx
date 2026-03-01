import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AnimatePresence } from 'framer-motion'
import Layout from './components/Layout/Layout'
import Dashboard from './pages/Dashboard'
import RootCause from './pages/RootCause'
import Search from './pages/Search'
import Models from './pages/Models'
import Architecture from './pages/Architecture'

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <AnimatePresence mode="wait">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/root-cause" element={<RootCause />} />
            <Route path="/search" element={<Search />} />
            <Route path="/models" element={<Models />} />
            <Route path="/architecture" element={<Architecture />} />
          </Routes>
        </AnimatePresence>
      </Layout>
    </BrowserRouter>
  )
}
