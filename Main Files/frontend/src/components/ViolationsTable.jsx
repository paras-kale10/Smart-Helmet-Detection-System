import { useState, useEffect, useCallback } from 'react'

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' })
}

export default function ViolationsTable() {
  const [violations, setViolations] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [expandedImg, setExpandedImg] = useState(null)

  const fetchViolations = useCallback(async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams({ page, per_page: 15 })
      if (search.trim()) params.set('search', search.trim())
      const res = await fetch(`/api/violations?${params}`)
      const data = await res.json()
      setViolations(data.violations ?? [])
      setTotal(data.total ?? 0)
      setPages(data.pages ?? 1)
    } catch (_) {}
    setLoading(false)
  }, [page, search])

  useEffect(() => { fetchViolations() }, [fetchViolations])

  // Auto-refresh every 10s
  useEffect(() => {
    const id = setInterval(fetchViolations, 10000)
    return () => clearInterval(id)
  }, [fetchViolations])

  const handleDelete = async (vid) => {
    if (!confirm('Remove this violation record?')) return
    await fetch(`/api/violations/${vid}`, { method: 'DELETE' })
    fetchViolations()
  }

  function confidenceColor(c) {
    if (c >= 0.9) return 'var(--danger)'
    if (c >= 0.8) return 'var(--warning)'
    return 'var(--success)'
  }

  return (
    <div>
      {/* Image lightbox */}
      {expandedImg && (
        <div
          onClick={() => setExpandedImg(null)}
          style={{
            position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.85)',
            zIndex: 1000, display: 'flex', alignItems: 'center', justifyContent: 'center',
            cursor: 'zoom-out',
          }}
        >
          <img
            src={expandedImg}
            alt="Violation"
            style={{ maxWidth: '80vw', maxHeight: '80vh', borderRadius: 12, boxShadow: '0 0 60px rgba(255,59,92,0.4)' }}
          />
        </div>
      )}

      {/* Header row */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
        <div style={{ flex: 1, position: 'relative' }}>
          <span style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }}>🔍</span>
          <input
            className="search-input"
            placeholder="Search by plate number, location, type…"
            value={search}
            onChange={e => { setSearch(e.target.value); setPage(1) }}
            style={{ paddingLeft: 34 }}
          />
        </div>
        <span style={{ color: 'var(--text-muted)', fontSize: 13, whiteSpace: 'nowrap' }}>
          {total} Records
        </span>
        <button className="btn btn-ghost" onClick={fetchViolations}>↻ Refresh</button>
      </div>

      {/* Table */}
      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>IMAGE</th>
                <th>PLATE NUMBER</th>
                <th>VIOLATION TYPE</th>
                <th>DATE</th>
                <th>TIME</th>
                <th>LOCATION</th>
                <th>CONF</th>
                <th>FLAGS</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr>
                  <td colSpan={10}>
                    <div style={{ display: 'flex', justifyContent: 'center', padding: 40 }}>
                      <div className="spinner" />
                    </div>
                  </td>
                </tr>
              ) : violations.length === 0 ? (
                <tr>
                  <td colSpan={10}>
                    <div className="empty-state">
                      <span className="empty-icon">🔍</span>
                      <p>No violations found</p>
                    </div>
                  </td>
                </tr>
              ) : violations.map(v => (
                <tr key={v.violation_id}>
                  <td style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', fontSize: 12 }}>
                    #{v.violation_id}
                  </td>
                  <td>
                    {v.image_path ? (
                      <img
                        src={`/static/${v.image_path}`}
                        alt="violation"
                        className="violation-thumb"
                        onClick={() => setExpandedImg(`/static/${v.image_path}`)}
                      />
                    ) : (
                      <div style={{ width: 64, height: 48, background: 'rgba(255,255,255,0.05)', borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 20 }}>
                        📷
                      </div>
                    )}
                  </td>
                  <td>
                    <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: 'var(--accent)', fontSize: 14 }}>
                      {v.vehicle_number}
                    </span>
                  </td>
                  <td>
                    <span className="badge badge-danger">{v.violation_type}</span>
                  </td>
                  <td style={{ color: 'var(--text-secondary)', fontSize: 12 }}>{v.date}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--text-secondary)' }}>{v.time}</td>
                  <td style={{ maxWidth: 180, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', color: 'var(--text-secondary)', fontSize: 12 }}>
                    {v.location}
                  </td>
                  <td>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: confidenceColor(v.confidence) }}>
                      {(v.confidence * 100).toFixed(0)}%
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: 4, flexDirection: 'column' }}>
                      {v.is_repeat ? (
                        <span className="badge badge-danger" style={{ fontSize: 9 }}>⚠ Repeat</span>
                      ) : (
                        <span className="badge badge-muted" style={{ fontSize: 9 }}>First</span>
                      )}
                      {v.rider_count >= 3 && (
                        <span className="badge badge-warning" style={{ fontSize: 9 }}>Triple</span>
                      )}
                    </div>
                  </td>
                  <td>
                    <button
                      className="btn btn-danger"
                      style={{ padding: '4px 10px', fontSize: 11 }}
                      onClick={() => handleDelete(v.violation_id)}
                    >
                      🗑
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {pages > 1 && (
          <div className="pagination">
            <button className="pag-btn" onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>‹</button>
            {Array.from({ length: Math.min(pages, 7) }, (_, i) => i + 1).map(p => (
              <button key={p} className={`pag-btn ${p === page ? 'active' : ''}`} onClick={() => setPage(p)}>{p}</button>
            ))}
            <button className="pag-btn" onClick={() => setPage(p => Math.min(pages, p + 1))} disabled={page === pages}>›</button>
          </div>
        )}
      </div>
    </div>
  )
}
