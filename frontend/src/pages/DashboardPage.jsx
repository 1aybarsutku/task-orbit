import { useMemo, useState } from "react"
import { MetricCard } from "../components/dashboard/MetricCard"
import { StatusPie } from "../components/dashboard/StatusPie"
import { WeeklyActivityChart } from "../components/dashboard/WeeklyActivityChart"

const STATUS_CONFIG = [
  { id: "backlog", label: "Backlog" },
  { id: "todo", label: "Todo" },
  { id: "in_progress", label: "In Progress" },
  { id: "review", label: "Review" },
  { id: "done", label: "Done" },
]

function normalizeStatus(status) {
  const value = String(status || "").trim().toLowerCase()

  if (value === "in progress") return "in_progress"
  if (value === "to do") return "todo"
  if (value === "completed") return "done"

  return value.replace(/\s+/g, "_")
}

function isoDate(date) {
  return date.toISOString().slice(0, 10)
}

export function DashboardPage({ snapshot, loading }) {
  const [selectedProjectId, setSelectedProjectId] = useState("")
  const [selectedSprintId, setSelectedSprintId] = useState("")

  const tasks = snapshot?.tasks || []
  const projects = snapshot?.projects || []
  const sprints = snapshot?.sprints || []

  const selectableSprints = useMemo(() => {
    if (!selectedProjectId) return sprints

    return sprints.filter(
      (sprint) => String(sprint.project_id || "") === String(selectedProjectId)
    )
  }, [sprints, selectedProjectId])

  const filteredTasks = useMemo(() => {
    return tasks.filter((task) => {
      if (selectedProjectId && String(task.project_id || "") !== String(selectedProjectId)) {
        return false
      }

      if (selectedSprintId && String(task.sprint_id || "") !== String(selectedSprintId)) {
        return false
      }

      return true
    })
  }, [tasks, selectedProjectId, selectedSprintId])

  const dashboard = useMemo(() => {
    const totalTasks = filteredTasks.length
    const doneCount = filteredTasks.filter(
      (task) => normalizeStatus(task.status) === "done"
    ).length
    const activeTasks = totalTasks - doneCount

    const today = new Date()
    today.setHours(0, 0, 0, 0)

    const overdueTasks = filteredTasks.filter((task) => {
      if (!task.due_date) return false
      if (normalizeStatus(task.status) === "done") return false

      const dueDate = new Date(task.due_date)
      if (Number.isNaN(dueDate.getTime())) return false
      dueDate.setHours(0, 0, 0, 0)
      return dueDate < today
    }).length

    const sprintProgress = totalTasks > 0 ? Math.round((doneCount / totalTasks) * 100) : 0

    return {
      total_tasks: totalTasks,
      active_tasks: activeTasks,
      overdue_tasks: overdueTasks,
      sprint_progress: sprintProgress,
    }
  }, [filteredTasks])

  const statusBreakdown = useMemo(() => {
    const counts = STATUS_CONFIG.reduce((acc, item) => {
      acc[item.id] = 0
      return acc
    }, {})

    filteredTasks.forEach((task) => {
      const status = normalizeStatus(task.status)
      if (status in counts) {
        counts[status] += 1
      }
    })

    return STATUS_CONFIG.map((item) => ({
      label: item.label,
      value: counts[item.id],
    }))
  }, [filteredTasks])

  const weeklyActivity = useMemo(() => {
    const today = new Date()
    today.setHours(0, 0, 0, 0)

    const dates = Array.from({ length: 7 }).map((_, index) => {
      const date = new Date(today)
      date.setDate(today.getDate() - (6 - index))
      return date
    })

    const buckets = new Map(dates.map((date) => [isoDate(date), 0]))

    filteredTasks.forEach((task) => {
      const sourceDate = task.updated_at || task.created_at
      if (!sourceDate) return

      const parsed = new Date(sourceDate)
      if (Number.isNaN(parsed.getTime())) return

      parsed.setHours(0, 0, 0, 0)
      const key = isoDate(parsed)

      if (buckets.has(key)) {
        buckets.set(key, (buckets.get(key) || 0) + 1)
      }
    })

    return Array.from(buckets.entries()).map(([date, count]) => ({ date, count }))
  }, [filteredTasks])

  const handleProjectChange = (value) => {
    setSelectedProjectId(value)

    if (!value) return

    const nextProjectSprints = sprints.filter(
      (sprint) => String(sprint.project_id || "") === String(value)
    )

    const sprintStillValid = nextProjectSprints.some(
      (sprint) => String(sprint.id) === String(selectedSprintId)
    )

    if (!sprintStillValid) {
      setSelectedSprintId("")
    }
  }

  return (
    <section className="page dashboard-page">
      <div className="page-copy">
        <p className="eyebrow">Dashboard</p>
        <h2>Quietly fast project control for every tenant.</h2>
        <p>
          Minimal like Notion, sharp like Linear. This workspace view keeps delivery,
          risk and sprint flow visible without feeling heavy.
        </p>
      </div>

      <div className="panel">
        <div className="filters-row">
          <select
            value={selectedProjectId}
            onChange={(event) => handleProjectChange(event.target.value)}
          >
            <option value="">All projects</option>
            {projects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>

          <select
            value={selectedSprintId}
            onChange={(event) => setSelectedSprintId(event.target.value)}
          >
            <option value="">All sprints</option>
            {selectableSprints.map((sprint) => (
              <option key={sprint.id} value={sprint.id}>
                {sprint.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="metric-grid">
        <MetricCard label="Total tasks" value={dashboard.total_tasks} tone="amber" loading={loading} />
        <MetricCard label="Active tasks" value={dashboard.active_tasks} tone="sky" loading={loading} />
        <MetricCard label="Overdue tasks" value={dashboard.overdue_tasks} tone="rose" loading={loading} />
        <MetricCard label="Sprint progress" value={`${dashboard.sprint_progress}%`} tone="emerald" loading={loading} />
      </div>

      <div className="dashboard-grid">
        <StatusPie data={statusBreakdown} />
        <WeeklyActivityChart data={weeklyActivity} />
      </div>
    </section>
  )
}
