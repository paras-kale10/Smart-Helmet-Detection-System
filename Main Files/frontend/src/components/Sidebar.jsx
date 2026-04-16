export default function Sidebar({ views, activeView, onNavigate, violationCount }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <span className="logo-icon">🪖</span>
        <h2>Smart Helmet<br/>Detection</h2>
        <p>Traffic Monitoring System</p>
      </div>

      <nav className="sidebar-nav">
        {views.map(view => (
          <div
            key={view.id}
            id={`nav-${view.id}`}
            className={`nav-item ${activeView === view.id ? 'active' : ''}`}
            onClick={() => onNavigate(view.id)}
          >
            <span className="nav-icon">{view.icon}</span>
            <span className="nav-label">{view.label}</span>
            {view.id === 'violations' && violationCount > 0 && (
              <span className="nav-badge">{violationCount}</span>
            )}
          </div>
        ))}
      </nav>

      <div className="sidebar-status">
        <span className="status-dot" />
        <span style={{ color: 'var(--text-muted)', fontSize: '11px' }}>
          System Active · Simulation Mode
        </span>
      </div>
    </aside>
  )
}
