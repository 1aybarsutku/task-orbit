import { useMemo, useState } from "react"
import { boardColumns } from "../features/workspace/mockData"
import KanbanBoard from "../components/board/KanbanBoard"

export function BoardPage({ snapshot, tasks, onOpenTask, onMoveTask }) {
  const [selectedProjectId, setSelectedProjectId] = useState("")
  const [selectedSprintId, setSelectedSprintId] = useState("")

  const projects = snapshot?.projects || []
  const sprints = snapshot?.sprints || []

  const selectableSprints = useMemo(() => {
    if (!selectedProjectId) {
      return sprints
    }

    return sprints.filter(
      (sprint) => String(sprint.project_id || "") === String(selectedProjectId)
    )
  }, [sprints, selectedProjectId])

  const visibleTasks = useMemo(() => {
    return (tasks || []).filter((task) => {
      if (selectedProjectId && String(task.project_id || "") !== String(selectedProjectId)) {
        return false
      }

      if (selectedSprintId && String(task.sprint_id || "") !== String(selectedSprintId)) {
        return false
      }

      return true
    })
  }, [tasks, selectedProjectId, selectedSprintId])

  const activeSprint = selectedSprintId
    ? sprints.find((item) => String(item.id) === String(selectedSprintId)) || null
    : sprints.find((item) => item.status === "active") || null

  const boardName = useMemo(() => {
    if (selectedSprintId) {
      const sprint = sprints.find((item) => String(item.id) === String(selectedSprintId))
      if (sprint) return `${sprint.name} Sprint Board`
    }

    if (selectedProjectId) {
      const project = projects.find((item) => String(item.id) === String(selectedProjectId))
      if (project) return `${project.name} Project Board`
    }

    return "General Board"
  }, [selectedProjectId, selectedSprintId, projects, sprints])

  const handleProjectChange = (value) => {
    setSelectedProjectId(value)

    if (!value) {
      return
    }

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
    <section className="page board-page">
      <div className="page-copy board-copy">
        <div className="board-copy-main">
          <p className="eyebrow">Kanban Board</p>
          <h2>Move work across backlog, delivery and review in one place.</h2>
        </div>

        <div className="board-summary">
          <span>{boardName}</span>
          <span>{visibleTasks?.length || 0} visible tasks</span>
          <span>{activeSprint?.name || "No active sprint"}</span>
        </div>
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

      <div className="board-page-content">
        <KanbanBoard
          columns={boardColumns}
          tasks={visibleTasks || []}
          members={snapshot?.members || []}
          onOpenTask={onOpenTask}
          onMoveTask={onMoveTask}
        />
      </div>
    </section>
  )
}
