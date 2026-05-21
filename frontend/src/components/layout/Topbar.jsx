import { useState } from 'react'

export function Topbar({
  workspace,
  currentUser,
  searchQuery,
  onSearchChange,
}) {
  const [notificationsOpen, setNotificationsOpen] = useState(false)

  const notifications = workspace?.notifications || []

  return (
    <header className="topbar">
      <div className="workspace-switch">
        <span className="workspace-badge">
          {currentUser?.initials || 'NA'}
        </span>

        <div>
          <strong>{workspace?.name || 'Task Orbit'}</strong>
        </div>
      </div>

      <label className="search-shell">
        <span>Search</span>
        <input
          type="search"
          placeholder="Search tasks, labels, sprint notes..."
          value={searchQuery || ''}
          onChange={(event) => onSearchChange(event.target.value)}
        />
      </label>

      <div className="topbar-actions">
        <div className="notification-shell">
          <button
            type="button"
            className="ghost-button bell-button"
            onClick={() => setNotificationsOpen((prev) => !prev)}
          >
            Notifications
            {notifications.length > 0 && (
              <span className="notification-count">
                {notifications.length}
              </span>
            )}
          </button>

          {notificationsOpen && (
            <div className="notification-panel">
              <div className="panel-head">
                <strong>Notifications</strong>
                <span>{notifications.length}</span>
              </div>

              {notifications.length > 0 ? (
                <div className="notification-list">
                  {notifications.map((item) => (
                    <div key={item.id} className="notification-item">
                      <strong>{item.title || 'Notification'}</strong>
                      <span>{item.message || item.text || 'No message'}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="empty-text">Henüz bildirim yok.</p>
              )}
            </div>
          )}
        </div>

        <button type="button" className="profile-pill">
          <span>{currentUser?.initials || 'NA'}</span>
          <strong title={currentUser?.email || currentUser?.full_name || 'User'}>
            {currentUser?.email || currentUser?.full_name || 'User'}
          </strong>
        </button>
      </div>
    </header>
  )
}
