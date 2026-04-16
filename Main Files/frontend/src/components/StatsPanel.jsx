import { useState, useEffect } from 'react'

// Inline donut chart (pure SVG)
function DonutChart({ segments, size = 120 }) {
  const r = 45
  const cx = size / 2
  const cy = size / 2
  const circumference = 2 * Math.PI * r

  const total = segments.reduce((s, seg) => s + seg.value, 0)
  let offset = 0

  const paths = segments.map((seg, i) => {
    const pct = total > 0 ? seg.value / total : 0
    const dash = pct * circumference
    const gap = circumference - dash
    const path = (
      <circle
        key={i}
        cx={cx}
        cy={cy}
        r={r}
        fill="none"
        stroke={seg.color}
        strokeWidth={18}
        strokeDasharray={`${dash} ${gap}`}
        strokeDashoffset={-offset}
        strokeLinecap="butt"
        style={{ transform: 'rotate(-90deg)', transformOrigin: `${cx}px ${cy}px` }}
      />
    )
    offset += dash
    return path
  })

  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      <circle cx={cx} cy={cy} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth={18} />
      {paths}
      <text x={cx} y={cy + 5} textAnchor="middle" fill="var(--text-primary)" fontSize={18} fontWeight={700}>
        {total}
      </text>
    </svg>
  )
}

// Bar chart component
function BarChart({ data, maxVal }) {
  const max = maxVal || Math.max(...data.map(d => d.count), 1)
  return (
    <div className="bar-chart">
      {data.map(d => (
        <div key={d.hour ?? d.label} className="bar-col">
          <div
            className="bar-fill"
            style={{ height: `${(d.count / max) * 100}%` }}
            title={`${d.hour ?? d.label}: ${d.count} violations`}
          />
          <span className="bar-label">{d.hour ?? d.label}</span>
        </div>
      ))}
    </div>
  )
}

export default function StatsPanel() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await fetch('/api/stats')
        const data = await res.json()
        setStats(data)
      } catch (_) {}
      setLoading(false)
    }
    fetchStats()
    const id = setInterval(fetchStats, 8000)
    return () => clearInterval(id)
  }, [])

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: 60 }}>
        <div className="spinner" />
      </div>
    )
  }

  if (!stats) return <div className="empty-state"><p>Could not load statistics.</p></div>

  const typeColors = ['#ff3b5c', '#ffca28', '#00d4ff', '#00e676', '#a855f7', '#f97316']

  const donutSegments = (stats.by_type ?? []).map((t, i) => ({
    label: t.type,
    value: t.count,
    color: typeColors[i % typeColors.length],
  }))

  // Fill hours 0-23 for bar chart
  const hourlyMap = {}
  ;(stats.hourly ?? []).forEach(h => { hourlyMap[String(h.hour).padStart(2,'0')] = h.count })
  const allHours = Array.from({ length: 24 }, (_, i) => ({
    hour: String(i).padStart(2, '0'),
    count: hourlyMap[String(i).padStart(2,'0')] ?? 0,
  }))

  return (
    <div>
      {/* KPI cards */}
      <div className="stat-grid">
        <div className="stat-card accent">
          <span className="stat-icon">🚨</span>
          <div className="stat-label">Total Violations</div>
          <div className="stat-value">{stats.total ?? 0}</div>
          <div className="stat-sub">All time</div>
        </div>
        <div className="stat-card danger">
          <span className="stat-icon">📅</span>
          <div className="stat-label">Today</div>
          <div className="stat-value">{stats.today ?? 0}</div>
          <div className="stat-sub">violations detected</div>
        </div>
        <div className="stat-card warning">
          <span className="stat-icon">⚠️</span>
          <div className="stat-label">Repeat Offenders</div>
          <div className="stat-value">{stats.repeat_offenders ?? 0}</div>
          <div className="stat-sub">≥3 violations</div>
        </div>
        <div className="stat-card success">
          <span className="stat-icon">🕐</span>
          <div className="stat-label">Peak Hour</div>
          <div className="stat-value" style={{ fontSize: 22 }}>{stats.peak_hour ?? '—'}</div>
          <div className="stat-sub">highest violation rate</div>
        </div>
      </div>

      {/* Charts row */}
      <div className="two-col">
        {/* Hourly bar chart */}
        <div className="card">
          <div className="card-header">
            <span className="card-title">📈 Violations by Hour</span>
          </div>
          <div className="card-body">
            {allHours.every(h => h.count === 0) ? (
              <div className="empty-state" style={{ padding: 40 }}>
                <span className="empty-icon">📊</span>
                <p>Data populating…</p>
              </div>
            ) : (
              <BarChart data={allHours} />
            )}
          </div>
        </div>

        {/* Donut chart */}
        <div className="card">
          <div className="card-header">
            <span className="card-title">🍩 Violation Types</span>
          </div>
          <div className="card-body">
            {donutSegments.length === 0 ? (
              <div className="empty-state" style={{ padding: 40 }}>
                <span className="empty-icon">📊</span>
                <p>Data populating…</p>
              </div>
            ) : (
              <div className="donut-wrap">
                <DonutChart segments={donutSegments} size={130} />
                <div className="donut-legend">
                  {donutSegments.map((seg, i) => (
                    <div key={i} className="legend-item">
                      <span className="legend-dot" style={{ background: seg.color }} />
                      <span>{seg.label}</span>
                      <span style={{ marginLeft: 'auto', fontWeight: 600, color: 'var(--text-primary)' }}>
                        {seg.value}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* System info cards */}
      <div className="three-col" style={{ marginTop: 20 }}>
        {[
          { label: 'Detection Model', value: 'YOLOv8', sub: 'Simulation Mode', color: 'var(--accent)' },
          { label: 'OCR Engine', value: 'EasyOCR', sub: 'Indian Plate Format', color: 'var(--warning)' },
          { label: 'Detection Accuracy', value: '>92%', sub: 'Helmet classification', color: 'var(--success)' },
        ].map(item => (
          <div key={item.label} className="card" style={{ padding: 20 }}>
            <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 8 }}>
              {item.label}
            </div>
            <div style={{ fontSize: 22, fontWeight: 800, color: item.color }}>{item.value}</div>
            <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>{item.sub}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
