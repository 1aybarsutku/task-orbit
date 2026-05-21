import { useMemo, useState } from "react"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import {
  createTask,
  getProjects,
  getSprints,
  getTasks,
  getTeams,
} from "../api/workspaceApi"

const initialForm = {
  title: "",
  description: "",
  priority: "medium",
  labels: "",
  due_date: "",
  project_id: "",
  sprint_id: "",
  team_id: "",
  assigned_to: "",
  status: "backlog",
}

export function TasksPage() {
  const queryClient = useQueryClient()
  const [isOpen, setIsOpen] = useState(false)
  const [filters, setFilters] = useState({
    project_id: "",
    sprint_id: "",
    team_id: "",
    status: "",
  })
  const [form, setForm] = useState(initialForm)
  const [formError, setFormError] = useState("")

  const tasksQuery = useQuery({
    queryKey: ["tasks", filters],
    queryFn: () => getTasks(filters),
  })

  const teamsQuery = useQuery({
    queryKey: ["teams"],
    queryFn: getTeams,
  })

  const projectsQuery = useQuery({
    queryKey: ["projects"],
    queryFn: () => getProjects(),
  })

  const sprintsQuery = useQuery({
    queryKey: ["sprints"],
    queryFn: () => getSprints(),
  })

  const createTaskMutation = useMutation({
    mutationFn: createTask,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks"] })
      setForm(initialForm)
      setFormError("")
      setIsOpen(false)
    },
  })

  const teamMap = useMemo(() => {
    return Object.fromEntries((teamsQuery.data || []).map((team) => [team.id, team]))
  }, [teamsQuery.data])

  const projectMap = useMemo(() => {
    return Object.fromEntries((projectsQuery.data || []).map((project) => [project.id, project]))
  }, [projectsQuery.data])

  const sprintMap = useMemo(() => {
    return Object.fromEntries((sprintsQuery.data || []).map((sprint) => [sprint.id, sprint]))
  }, [sprintsQuery.data])

  const selectableSprints = useMemo(() => {
    if (!form.project_id) {
      // Sprint board mode: only independent sprints.
      return (sprintsQuery.data || []).filter((sprint) => !sprint.project_id)
    }

    return (sprintsQuery.data || []).filter(
      (sprint) => String(sprint.project_id || "") === String(form.project_id)
    )
  }, [sprintsQuery.data, form.project_id])

  const handleProjectChange = (projectId) => {
    setForm((prev) => {
      const currentSprint = (sprintsQuery.data || []).find(
        (sprint) => String(sprint.id) === String(prev.sprint_id)
      )

      if (!projectId) {
        const keepSprint = currentSprint && !currentSprint.project_id
        return {
          ...prev,
          project_id: "",
          sprint_id: keepSprint ? prev.sprint_id : "",
        }
      }

      const keepSprint =
        !currentSprint ||
        !currentSprint.project_id ||
        String(currentSprint.project_id) === String(projectId)

      return {
        ...prev,
        project_id: projectId,
        sprint_id: keepSprint ? prev.sprint_id : "",
      }
    })
  }

  const handleSubmit = (event) => {
    event.preventDefault()
    setFormError("")

    const projectId = form.project_id ? Number(form.project_id) : null
    const sprintId = form.sprint_id ? Number(form.sprint_id) : null

    if (!projectId && !sprintId) {
      setFormError("Select a project or an independent sprint.")
      return
    }

    const selectedSprint = sprintId
      ? (sprintsQuery.data || []).find((item) => item.id === sprintId)
      : null

    if (sprintId && !selectedSprint) {
      setFormError("Selected sprint not found.")
      return
    }

    if (!projectId && selectedSprint?.project_id) {
      setFormError("For sprint board mode, select a sprint that is not linked to a project.")
      return
    }

    if (
      projectId &&
      selectedSprint?.project_id &&
      Number(selectedSprint.project_id) !== Number(projectId)
    ) {
      setFormError("Selected sprint belongs to another project.")
      return
    }

    createTaskMutation.mutate(
      {
        title: form.title,
        description: form.description || null,
        priority: form.priority,
        labels: form.labels
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        due_date: form.due_date || null,
        project_id: projectId,
        board_id: null,
        sprint_id: sprintId,
        team_id: form.team_id ? Number(form.team_id) : null,
        assigned_to: form.assigned_to ? Number(form.assigned_to) : null,
        status: "backlog",
      },
      {
        onError: (error) => {
          setFormError(error?.message || "Task could not be created.")
        },
      }
    )
  }

  return (
    <section className="page">
      <div className="page-copy">
        <p className="eyebrow">Tasks</p>
        <h2>Create and manage tasks before they flow into the board backlog.</h2>
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Task controls</strong>
          <button type="button" className="ghost-button" onClick={() => setIsOpen((v) => !v)}>
            {isOpen ? "Close form" : "Add task"}
          </button>
        </div>

        {isOpen && (
          <form className="form-grid" onSubmit={handleSubmit}>
            <input
              placeholder="Task title"
              value={form.title}
              onChange={(e) => setForm((prev) => ({ ...prev, title: e.target.value }))}
              required
            />

            <textarea
              placeholder="Description"
              value={form.description}
              onChange={(e) => setForm((prev) => ({ ...prev, description: e.target.value }))}
            />

            <select
              value={form.priority}
              onChange={(e) => setForm((prev) => ({ ...prev, priority: e.target.value }))}
            >
              <option value="low">low</option>
              <option value="medium">medium</option>
              <option value="high">high</option>
              <option value="urgent">urgent</option>
            </select>

            <input
              placeholder="Labels (comma separated)"
              value={form.labels}
              onChange={(e) => setForm((prev) => ({ ...prev, labels: e.target.value }))}
            />

            <input
              type="date"
              value={form.due_date}
              onChange={(e) => setForm((prev) => ({ ...prev, due_date: e.target.value }))}
            />

            <select
              value={form.project_id}
              onChange={(e) => handleProjectChange(e.target.value)}
            >
              <option value="">No project (use sprint board)</option>
              {(projectsQuery.data || []).map((project) => (
                <option key={project.id} value={project.id}>
                  {project.name}
                </option>
              ))}
            </select>

            <select
              value={form.sprint_id}
              onChange={(e) => setForm((prev) => ({ ...prev, sprint_id: e.target.value }))}
            >
              <option value="">{form.project_id ? "No sprint" : "Select independent sprint (optional)"}</option>
              {selectableSprints.map((sprint) => (
                <option key={sprint.id} value={sprint.id}>
                  {sprint.name}
                </option>
              ))}
            </select>

            <select
              value={form.team_id}
              onChange={(e) => setForm((prev) => ({ ...prev, team_id: e.target.value }))}
            >
              <option value="">No team</option>
              {(teamsQuery.data || []).map((team) => (
                <option key={team.id} value={team.id}>
                  {team.name}
                </option>
              ))}
            </select>

            <button type="submit" className="ghost-button" disabled={createTaskMutation.isPending}>
              {createTaskMutation.isPending ? "Saving..." : "Create task"}
            </button>

            {formError && <p className="error-message">{formError}</p>}
          </form>
        )}
      </div>

      <div className="panel">
        <div className="filters-row">
          <select
            value={filters.project_id}
            onChange={(e) => setFilters((prev) => ({ ...prev, project_id: e.target.value }))}
          >
            <option value="">All projects</option>
            {(projectsQuery.data || []).map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>

          <select
            value={filters.sprint_id}
            onChange={(e) => setFilters((prev) => ({ ...prev, sprint_id: e.target.value }))}
          >
            <option value="">All sprints</option>
            {(sprintsQuery.data || []).map((sprint) => (
              <option key={sprint.id} value={sprint.id}>
                {sprint.name}
              </option>
            ))}
          </select>

          <select
            value={filters.team_id}
            onChange={(e) => setFilters((prev) => ({ ...prev, team_id: e.target.value }))}
          >
            <option value="">All teams</option>
            {(teamsQuery.data || []).map((team) => (
              <option key={team.id} value={team.id}>
                {team.name}
              </option>
            ))}
          </select>

          <select
            value={filters.status}
            onChange={(e) => setFilters((prev) => ({ ...prev, status: e.target.value }))}
          >
            <option value="">All statuses</option>
            <option value="backlog">backlog</option>
            <option value="in_progress">in_progress</option>
            <option value="review">review</option>
            <option value="done">done</option>
          </select>
        </div>

        <div className="list-stack">
          {(tasksQuery.data || []).map((task) => (
            <div key={task.id} className="list-row">
              <strong>{task.title}</strong>
              <span>{task.description || "No description"}</span>
              <span>Status: {task.status}</span>
              <span>
                Project:{" "}
                {task.project_id ? projectMap[task.project_id]?.name || task.project_id : "No project"}
              </span>
              <span>Sprint: {sprintMap[task.sprint_id]?.name || "No sprint"}</span>
              <span>Team: {teamMap[task.team_id]?.name || "No team"}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
