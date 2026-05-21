import { useMemo, useState } from "react"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { createSprint, getProjects, getSprints } from "../api/workspaceApi"

const initialForm = {
  name: "",
  goal: "",
  status: "planned",
  start_date: "",
  end_date: "",
  planned_start_date: "",
  planned_end_date: "",
  duration_days: 14,
  project_id: "",
}

function isOverdue(sprint) {
  if (!sprint.end_date || sprint.status === "completed") {
    return false
  }

  const today = new Date()
  const end = new Date(sprint.end_date)

  return today > end
}

export function SprintsPage() {
  const queryClient = useQueryClient()
  const [form, setForm] = useState(initialForm)

  const sprintsQuery = useQuery({
    queryKey: ["sprints"],
    queryFn: () => getSprints(),
  })

  const projectsQuery = useQuery({
    queryKey: ["projects"],
    queryFn: () => getProjects(),
  })

  const createSprintMutation = useMutation({
    mutationFn: createSprint,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["sprints"] })
      queryClient.invalidateQueries({ queryKey: ["workspace-snapshot"] })
      setForm(initialForm)
    },
  })

  const projectMap = useMemo(() => {
    return Object.fromEntries(
      (projectsQuery.data || []).map((project) => [project.id, project])
    )
  }, [projectsQuery.data])

  const handleSubmit = (event) => {
    event.preventDefault()

    createSprintMutation.mutate({
      name: form.name,
      goal: form.goal || null,
      status: form.status,
      duration_days: Number(form.duration_days) || 14,
      project_id: form.project_id ? Number(form.project_id) : null,
      board_id: null,
      start_date: form.start_date || null,
      end_date: form.end_date || null,
      planned_start_date: form.planned_start_date || null,
      planned_end_date: form.planned_end_date || null,
    })
  }

  return (
    <section className="page">
      <div className="page-copy">
        <p className="eyebrow">Sprints</p>
        <h2>Create sprints. Project connection is optional.</h2>
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Create sprint</strong>
        </div>

        <form className="form-grid" onSubmit={handleSubmit}>
          <input
            placeholder="Sprint name"
            value={form.name}
            onChange={(event) =>
              setForm((prev) => ({ ...prev, name: event.target.value }))
            }
            required
          />

          <textarea
            placeholder="Sprint goal"
            value={form.goal}
            onChange={(event) =>
              setForm((prev) => ({ ...prev, goal: event.target.value }))
            }
          />

          <input
            type="number"
            min="1"
            placeholder="Duration days"
            value={form.duration_days}
            onChange={(event) =>
              setForm((prev) => ({
                ...prev,
                duration_days: event.target.value,
              }))
            }
          />

          <input
            type="date"
            value={form.start_date}
            onChange={(event) =>
              setForm((prev) => ({ ...prev, start_date: event.target.value }))
            }
          />

          <input
            type="date"
            value={form.end_date}
            onChange={(event) =>
              setForm((prev) => ({ ...prev, end_date: event.target.value }))
            }
          />

          <select
            value={form.project_id}
            onChange={(event) =>
              setForm((prev) => ({
                ...prev,
                project_id: event.target.value,
              }))
            }
          >
            <option value="">No project / optional</option>

            {(projectsQuery.data || []).map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>

          <button
            type="submit"
            className="ghost-button"
            disabled={createSprintMutation.isPending}
          >
            {createSprintMutation.isPending ? "Creating..." : "Create sprint"}
          </button>
        </form>

        {createSprintMutation.isSuccess && (
          <p className="success-message">Sprint created.</p>
        )}

        {createSprintMutation.isError && (
          <p className="error-message">
            Sprint could not be created: {createSprintMutation.error.message}
          </p>
        )}
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Sprints</strong>
          <span>{(sprintsQuery.data || []).length}</span>
        </div>

        <div className="list-stack">
          {(sprintsQuery.data || []).length === 0 && (
            <div className="empty-state">No sprints yet.</div>
          )}

          {(sprintsQuery.data || []).map((sprint) => (
            <div key={sprint.id} className="list-row">
              <strong>{sprint.name}</strong>
              <span>Status: {sprint.status}</span>
              <span>Duration: {sprint.duration_days} days</span>
              <span>
                Project:{" "}
                {sprint.project_id
                  ? projectMap[sprint.project_id]?.name || sprint.project_id
                  : "No project"}
              </span>
              <span>{isOverdue(sprint) ? "Overdue" : "On schedule"}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default SprintsPage