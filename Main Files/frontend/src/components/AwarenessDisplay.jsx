import { useState, useEffect, useRef } from 'react'

const CYCLE_DURATION = 10000 // ms per violator

export default function AwarenessDisplay() {
  const [events, setEvents] = useState([])
  const [currentIdx, setCurrentIdx] = useState(0)
  const [progress, setProgress] = useState(0)
  const progressRef = useRef(null)
  const startRef = useRef(Date.now())

  // Fetch violations for awareness display
  useEffect(() => {
    const fetchEvents = async () => {
      try {
        const res = await fetch('/api/violations?per_page=20&page=1')
        const data = await res.json()
        if (data.violations?.length > 0) {
          setEvents(data.violations)
          setCurrentIdx(0)
          startRef.current = Date.now()
        }
      } catch (_) {}
    }
    fetchEvents()
    const id = setInterval(fetchEvents, 15000)
    return () => clearInterval(id)
  }, [])

  // Progress bar and auto-cycle
  useEffect(() => {
    const tick = () => {
      const elapsed = Date.now() - startRef.current
      const pct = Math.min((elapsed / CYCLE_DURATION) * 100, 100)
      setProgress(pct)
      if (elapsed >= CYCLE_DURATION) {
        startRef.current = Date.now()
        setCurrentIdx(idx => (idx + 1) % Math.max(events.length, 1))
      }
    }
    progressRef.current = setInterval(tick, 100)
    return () => clearInterval(progressRef.current)
  }, [events.length])

  const violation = events[currentIdx]

  if (!violation) {
    return (
      <div className="awareness-screen" style={{ minHeight: 'calc(100vh - 58px)' }}>
        <div className="awareness-bg" />
        <div className="empty-state">
          <span className="empty-icon" style={{ fontSize: 72, opacity: 0.3 }}>📺</span>
          <p style={{ fontSize: 18, color: 'var(--text-muted)' }}>
            Awareness display active — waiting for violations…
          </p>
          <p style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 8 }}>
            Violations will appear here automatically as the simulation generates them
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="awareness-screen">
      <div className="awareness-bg" />

      {/* Banner */}
      <div className="awareness-banner" style={{ width: '100%' }}>
        <span className="warning-icon">⚠️</span>
        <h1>HELMET VIOLATION DETECTED</h1>
        <span className="warning-icon">⚠️</span>
      </div>

      {/* Main content */}
      <div className="awareness-main">
        <div className="awareness-image-wrap">
          {violation.image_path ? (
            <img
              src={`/static/${violation.image_path}`}
              alt="Violator"
              className="awareness-image"
            />
          ) : (
            <div style={{
              width: 400, height: 300,
              background: 'rgba(255,59,92,0.1)',
              borderRadius: 'var(--radius-lg)',
              border: '3px solid var(--danger)',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontSize: 64,
            }}>
              🚨
            </div>
          )}
          {/* ID badge overlay */}
          <div style={{
            position: 'absolute', bottom: -12, left: '50%', transform: 'translateX(-50%)',
            background: '#000', border: '2px solid var(--danger)', borderRadius: 8,
            padding: '4px 16px', whiteSpace: 'nowrap',
          }}>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: 11, color: 'var(--danger)', textTransform: 'uppercase', letterSpacing: 1 }}>
              Violation #{violation.violation_id}
            </span>
          </div>
        </div>

        <div className="awareness-info">
          <div>
            <div style={{ fontSize: 11, textTransform: 'uppercase', letterSpacing: 2, color: 'var(--text-muted)', marginBottom: 4 }}>
              Vehicle Number
            </div>
            <div className="awareness-plate">{violation.vehicle_number}</div>
          </div>

          <div>
            <div style={{ fontSize: 11, textTransform: 'uppercase', letterSpacing: 2, color: 'var(--text-muted)', marginBottom: 4 }}>
              Violation
            </div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              <span className="badge badge-danger" style={{ fontSize: 14, padding: '6px 14px' }}>
                {violation.violation_type}
              </span>
              {violation.is_repeat && (
                <span className="badge badge-warning" style={{ fontSize: 14, padding: '6px 14px' }}>
                  ⚠ Repeat Offender
                </span>
              )}
            </div>
          </div>

          <div>
            <div style={{ fontSize: 11, textTransform: 'uppercase', letterSpacing: 2, color: 'var(--text-muted)', marginBottom: 4 }}>
              Location
            </div>
            <div style={{ fontSize: 15, color: 'var(--text-primary)', fontWeight: 500 }}>
              📍 {violation.location}
            </div>
          </div>

          <div>
            <div style={{ fontSize: 11, textTransform: 'uppercase', letterSpacing: 2, color: 'var(--text-muted)', marginBottom: 4 }}>
              Recorded At
            </div>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: 14, color: 'var(--accent)' }}>
              {violation.date} · {violation.time}
            </div>
          </div>

          {/* Safety message */}
          <div style={{
            background: 'rgba(255,59,92,0.08)',
            border: '1px solid rgba(255,59,92,0.3)',
            borderRadius: 'var(--radius)',
            padding: '14px 16px',
          }}>
            <div className="awareness-message">🪖 Wear Your Helmet. Save Your Life.</div>
            <div className="awareness-submessage" style={{ marginTop: 6 }}>
              Helmet use reduces the risk of head injury by 69% and death by 42%.
              Violators will be fined by traffic authorities.
            </div>
          </div>
        </div>
      </div>

      {/* Footer with cycle progress */}
      <div className="awareness-footer">
        <div className="footer-text">
          Viewing {currentIdx + 1} of {events.length} violations · Auto-cycling
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>Next in {Math.max(0, Math.floor((CYCLE_DURATION - (progress / 100 * CYCLE_DURATION)) / 1000))}s</span>
          <div className="awareness-progress">
            <div className="awareness-progress-fill" style={{ width: `${progress}%` }} />
          </div>
        </div>
        <div className="footer-text" style={{ textAlign: 'right' }}>
          🏛 Traffic Management Authority
        </div>
      </div>
    </div>
  )
}
