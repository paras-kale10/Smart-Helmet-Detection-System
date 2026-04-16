import { useState, useEffect } from 'react'
import Sidebar from './components/Sidebar'
import Topbar from './components/Topbar'
import LiveFeed from './components/LiveFeed'
import ViolationsTable from './components/ViolationsTable'
import StatsPanel from './components/StatsPanel'
import AwarenessDisplay from './components/AwarenessDisplay'

const VIEWS = [
  { id: 'feed',       label: 'Live Feed',       icon: '📹' },
  { id: 'violations', label: 'Violations',       icon: '🚨' },
  { id: 'stats',      label: 'Statistics',       icon: '📊' },
  { id: 'awareness',  label: 'Awareness Display',icon: '📺' },
]

export default function App() {
  const [activeView, setActiveView] = useState('feed')
  const [violationCount, setViolationCount] = useState(0)

  useEffect(() => {
    const fetchTotal = async () => {
      try {
        const res = await fetch('/api/stats')
        if (res.ok) {
          const data = await res.json()
          setViolationCount(data.today ?? 0)
        }
      } catch (_) {}
    }
    fetchTotal()
    const interval = setInterval(fetchTotal, 8000)
    return () => clearInterval(interval)
  }, [])

  const viewTitle = VIEWS.find(v => v.id === activeView)?.label ?? ''

  return (
    <div className="app-shell">
      <Sidebar
        views={VIEWS}
        activeView={activeView}
        onNavigate={setActiveView}
        violationCount={violationCount}
      />
      <div className="main-content">
        <Topbar title={viewTitle} />
        <div className="page-area">
          {activeView === 'feed'       && <LiveFeed />}
          {activeView === 'violations' && <ViolationsTable />}
          {activeView === 'stats'      && <StatsPanel />}
          {activeView === 'awareness'  && <AwarenessDisplay />}
        </div>
      </div>
    </div>
  )
}
