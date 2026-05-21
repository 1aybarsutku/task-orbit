function normalizeTaskStatus(status) {
  const value = String(status || '').trim().toLowerCase()

  if (value === 'in progress') return 'in_progress'
  if (value === 'to do') return 'todo'
  if (value === 'completed') return 'done'

  return value.replace(/\s+/g, '_')
}

function normalizeSprintStatus(status) {
  return String(status || '').trim().toLowerCase()
}

export function Sidebar({ items, activePage, onSelect, snapshot }) {
  const sprints = snapshot?.sprints || []
  const tasks = snapshot?.tasks || []

  const activeSprint =
    sprints.find((sprint) => normalizeSprintStatus(sprint.status) === 'active') || null
  const healthTitle = activeSprint ? `${activeSprint.name} Health` : 'Sprint Health'

  const sprintScopedTasks = activeSprint
    ? tasks.filter((task) => task.sprint_id === activeSprint.id)
    : tasks

  const doneCount = sprintScopedTasks.filter(
    (task) => normalizeTaskStatus(task.status) === 'done'
  ).length

  const reviewCount = sprintScopedTasks.filter(
    (task) => normalizeTaskStatus(task.status) === 'review'
  ).length

  const sprintProgress =
    sprintScopedTasks.length > 0
      ? Math.round((doneCount / sprintScopedTasks.length) * 100)
      : Number(snapshot?.dashboard?.sprint_progress || 0)

  return (
    <aside className="sidebar">
      <div className="brand-panel">
        <div>
          <h1>Task Orbit</h1>
        </div>
      </div>

      <nav className="sidebar-nav">
        {items.map((item) => (
          <button
            key={item}
            type="button"
            className={`nav-item ${activePage === item ? 'active' : ''}`}
            onClick={() => onSelect(item)}
          >
            <span className="nav-dot" />
            {item}
          </button>
        ))}
      </nav>

      <div className="sidebar-card">
        <p className="eyebrow">{healthTitle}</p>
        <strong>{sprintProgress}% complete</strong>
        <span>{reviewCount} blockers waiting for review</span>
      </div>
    </aside>
  )
}
