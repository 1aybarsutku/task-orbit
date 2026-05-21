import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { createProject, getProjects } from '../api/workspaceApi'

const initialForm = {
  name: '',
  key: '',
  description: '',
  planned_sprint_count: 1,
}

export function ProjectsPage() {
  const queryClient = useQueryClient()
  const [form, setForm] = useState(initialForm)

  const projectsQuery = useQuery({
    queryKey: ['projects'],
    queryFn: () => getProjects(),
  })

  const createMutation = useMutation({
    mutationFn: createProject,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      queryClient.invalidateQueries({ queryKey: ['workspace-snapshot'] })
      setForm(initialForm)
    },
  })

  const projects = projectsQuery.data || []

  const handleChange = (field, value) => {
    setForm((prev) => ({
      ...prev,
      [field]: value,
    }))
  }

  const handleSubmit = (event) => {
    event.preventDefault()

    createMutation.mutate({
      name: form.name,
      key: form.key,
      description: form.description || null,
      planned_sprint_count: Number(form.planned_sprint_count) || 1,
    })
  }

  return (
    <section className="page projects-page">
      <div className="page-copy">
        <p className="eyebrow">Projects</p>
        <h2>Create projects and define how many sprints they are planned to run.</h2>
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Create project</strong>
        </div>

        <form className="form-grid" onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Project name"
            value={form.name}
            onChange={(event) => handleChange('name', event.target.value)}
            required
          />

          <input
            type="text"
            placeholder="Project key"
            value={form.key}
            onChange={(event) => handleChange('key', event.target.value)}
            required
          />

          <textarea
            placeholder="Description"
            value={form.description}
            onChange={(event) => handleChange('description', event.target.value)}
          />

          <input
            type="number"
            min="1"
            placeholder="Planned sprint count"
            value={form.planned_sprint_count}
            onChange={(event) =>
              handleChange('planned_sprint_count', event.target.value)
            }
          />

          <button
            type="submit"
            className="ghost-button"
            disabled={createMutation.isPending}
          >
            {createMutation.isPending ? 'Creating...' : 'Create project'}
          </button>
        </form>

        {createMutation.isSuccess && (
          <p className="success-message">Project created.</p>
        )}

        {createMutation.isError && (
          <p className="error-message">
            Project could not be created: {createMutation.error.message}
          </p>
        )}
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Projects</strong>
          <span>{projects.length}</span>
        </div>

        {projectsQuery.isLoading ? (
          <p>Loading projects...</p>
        ) : projects.length === 0 ? (
          <p className="empty-text">No projects yet.</p>
        ) : (
          <div className="list-stack">
            {projects.map((project) => (
              <div key={project.id} className="list-row">
                <div>
                  <strong>{project.name}</strong>
                  <span>{project.description || 'No description'}</span>
                </div>

                <div>
                  <strong>{project.key}</strong>
                  <span>
                    {project.planned_sprint_count || 0} planned sprints
                  </span>
                </div>

                <div>
                  <strong>{project.status || 'active'}</strong>
                  <span>Project #{project.id}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </section>
  )
}

export default ProjectsPage