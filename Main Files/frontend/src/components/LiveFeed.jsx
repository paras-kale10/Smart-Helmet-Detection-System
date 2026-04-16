import { useState, useEffect, useRef } from 'react'

function formatTime(timeStr) {
  if (!timeStr) return ''
  return timeStr.substring(0, 5)
}

export default function LiveFeed() {
  const [events, setEvents] = useState([])
  const [currentImage, setCurrentImage] = useState(null)
  const [isViolation, setIsViolation] = useState(false)
  const [status, setStatus] = useState({ simulation_running: false })
  const prevCountRef = useRef(0)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [feedRes, statusRes] = await Promise.all([
          fetch('/api/feed/latest'),
          fetch('/api/feed/status'),
        ])
        const feedData = await feedRes.json()
        const statusData = await statusRes.json()
        setStatus(statusData)

        if (feedData.events?.length > 0) {
          const newEvents = feedData.events
          setEvents(newEvents)

          // If new violation arrived, flash the camera view
          if (newEvents.length > prevCountRef.current) {
            const latest = newEvents[0]
            if (latest.image_path) {
              setCurrentImage(`/static/${latest.image_path}`)
              setIsViolation(true)
              setTimeout(() => setIsViolation(false), 3000)
            }
          }
          prevCountRef.current = newEvents.length
        }
      } catch (_) {}
    }

    fetchData()
    const interval = setInterval(fetchData, 2000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="feed-grid">
      {/* Camera view */}
      <div>
        <div className="card" style={{ marginBottom: 16 }}>
          <div className="card-header">
            <span className="card-title">📹 Camera Feed — CAM-01</span>
            <span className="badge badge-success">
              <span style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--success)', display: 'inline-block' }} />
              Active
            </span>
          </div>
          <div className="camera-view" style={{ aspectRatio: '16/10', position: 'relative' }}>
            {currentImage ? (
              <img
                src={currentImage}
                alt="Latest violation frame"
                className="camera-frame"
                style={{ objectFit: 'cover', width: '100%', height: '100%' }}
              />
            ) : (
              <div style={{
                width: '100%', height: '100%',
                background: 'linear-gradient(135deg, #0a1020 0%, #0d1930 100%)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                flexDirection: 'column', gap: 12,
              }}>
                <div style={{ fontSize: 48, opacity: 0.3 }}>📹</div>
                <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>
                  {status.simulation_running ? 'Waiting for violations…' : 'Simulator starting…'}
                </p>
              </div>
            )}
            {/* Overlay HUD */}
            <div className="camera-overlay">
              <div className="cam-label">
                <span className="rec-dot" />
                REC · {status.camera_id ?? 'CAM-01'}
              </div>
              {/* corner brackets */}
              {[
                { top: 8, left: 8, borderTop: '2px solid var(--accent)', borderLeft: '2px solid var(--accent)' },
                { top: 8, right: 8, borderTop: '2px solid var(--accent)', borderRight: '2px solid var(--accent)' },
                { bottom: 8, left: 8, borderBottom: '2px solid var(--accent)', borderLeft: '2px solid var(--accent)' },
                { bottom: 8, right: 8, borderBottom: '2px solid var(--accent)', borderRight: '2px solid var(--accent)' },
              ].map((s, i) => (
                <div key={i} style={{ position: 'absolute', width: 20, height: 20, ...s }} />
              ))}
            </div>
            {isViolation && <div className="violation-flash" />}
          </div>
        </div>

        {/* Detection pipeline status */}
        <div className="card">
          <div className="card-header">
            <span className="card-title">🔬 Detection Pipeline</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12 }}>
              {[
                { label: 'Preprocessing', color: 'var(--accent)', icon: '⚙️' },
                { label: 'Helmet Detection', color: 'var(--accent)', icon: '🪖' },
                { label: 'Plate Detection', color: 'var(--warning)', icon: '🔢' },
                { label: 'OCR Extraction', color: 'var(--success)', icon: '📝' },
              ].map(step => (
                <div key={step.label} style={{
                  background: 'rgba(255,255,255,0.03)',
                  borderRadius: 'var(--radius-sm)',
                  border: `1px solid ${step.color}30`,
                  padding: '10px 12px',
                  textAlign: 'center',
                }}>
                  <div style={{ fontSize: 20, marginBottom: 4 }}>{step.icon}</div>
                  <div style={{ fontSize: 10, color: step.color, fontWeight: 600, textTransform: 'uppercase', letterSpacing: 0.5 }}>
                    {step.label}
                  </div>
                  <div style={{ fontSize: 10, color: 'var(--success)', marginTop: 4 }}>● Online</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Event feed */}
      <div>
        <div className="card" style={{ height: '100%' }}>
          <div className="card-header">
            <span className="card-title">⚡ Live Violations</span>
            <span className="badge badge-danger">{events.length}</span>
          </div>
          <div style={{ padding: '12px', maxHeight: 560, overflowY: 'auto' }}>
            {events.length === 0 ? (
              <div className="empty-state">
                <span className="empty-icon">🔍</span>
                <p>Monitoring traffic…</p>
              </div>
            ) : (
              <div className="event-feed">
                {events.map((ev, i) => (
                  <div key={ev.violation_id ?? i} className={`event-item ${ev.violation_type ? 'violation' : ''}`}>
                    {ev.image_path && (
                      <img
                        src={`/static/${ev.image_path}`}
                        alt="violation"
                        className="event-thumb"
                      />
                    )}
                    <div className="event-info">
                      <div className="event-plate">{ev.vehicle_number}</div>
                      <div className="event-type">{ev.violation_type}</div>
                      <div className="event-location">{ev.location}</div>
                      {ev.is_repeat && (
                        <span className="badge badge-danger" style={{ marginTop: 4, fontSize: 9 }}>
                          ⚠ Repeat Offender
                        </span>
                      )}
                    </div>
                    <div className="event-time">{formatTime(ev.time)}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
