import { useMemo, useRef, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import {
  createReport,
  getProjects,
  getSprints,
  getTasks,
  getUsers,
} from '../api/workspaceApi'

const initialForm = {
  title: '',
  from_user_id: '',
  to_user_id: '',
  project_id: '',
  sprint_id: '',
  task_id: '',
  files: [],
}

export function ReportsPage() {
  const editorRef = useRef(null)
  const queryClient = useQueryClient()
  const [form, setForm] = useState(initialForm)

  const usersQuery = useQuery({
    queryKey: ['users'],
    queryFn: getUsers,
  })

  const projectsQuery = useQuery({
    queryKey: ['projects'],
    queryFn: () => getProjects(),
  })

  const sprintsQuery = useQuery({
    queryKey: ['sprints'],
    queryFn: () => getSprints(),
  })

  const tasksQuery = useQuery({
    queryKey: ['tasks'],
    queryFn: () => getTasks(),
  })

  const createReportMutation = useMutation({
    mutationFn: createReport,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['reports'] })

      setForm(initialForm)

      if (editorRef.current) {
        editorRef.current.innerHTML = '<p>Buraya rapor metnini yaz...</p>'
      }
    },
  })

  const users = usersQuery.data || []
  const projects = projectsQuery.data || []
  const sprints = sprintsQuery.data || []
  const tasks = tasksQuery.data || []

  const filteredSprints = useMemo(() => {
    if (!form.project_id) return sprints

    return sprints.filter(
      (sprint) => String(sprint.project_id) === String(form.project_id)
    )
  }, [sprints, form.project_id])

  const filteredTasks = useMemo(() => {
    let result = tasks

    if (form.project_id) {
      result = result.filter(
        (task) => String(task.project_id) === String(form.project_id)
      )
    }

    if (form.sprint_id) {
      result = result.filter(
        (task) => String(task.sprint_id) === String(form.sprint_id)
      )
    }

    return result
  }, [tasks, form.project_id, form.sprint_id])

  const handleChange = (field, value) => {
    setForm((prev) => {
      const next = { ...prev, [field]: value }

      if (field === 'project_id') {
        next.sprint_id = ''
        next.task_id = ''
      }

      if (field === 'sprint_id') {
        next.task_id = ''
      }

      return next
    })
  }

  const handleFiles = (event) => {
    const files = Array.from(event.target.files || [])

    setForm((prev) => ({
      ...prev,
      files,
    }))
  }

  const removeFile = (fileName) => {
    setForm((prev) => ({
      ...prev,
      files: prev.files.filter((file) => file.name !== fileName),
    }))
  }

  const exec = (command) => {
    document.execCommand(command, false, null)
    editorRef.current?.focus()
  }

  const handleSaveReport = () => {
    createReportMutation.mutate({
      title: form.title || 'Untitled report',
      content: editorRef.current?.innerHTML || '',
      from_user_id: form.from_user_id,
      to_user_id: form.to_user_id,
      project_id: form.project_id || null,
      sprint_id: form.sprint_id || null,
      task_id: form.task_id || null,
      files: form.files,
    })
  }

  return (
    <section className="page reports-page">
      <div className="page-copy">
        <p className="eyebrow">Reports</p>
        <h2>Create reports with project, sprint and task context.</h2>
        <p>
          Select sender, recipient and work context. Then write your report in
          the editor below.
        </p>
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Report details</strong>
        </div>

        <div className="form-grid">
          <input
            type="text"
            placeholder="Report title"
            value={form.title}
            onChange={(event) => handleChange('title', event.target.value)}
          />

          <select
            value={form.from_user_id}
            onChange={(event) =>
              handleChange('from_user_id', event.target.value)
            }
          >
            <option value="">Kimden seç</option>
            {users.map((user) => (
              <option key={user.id} value={user.id}>
                {user.full_name || user.email || `User ${user.id}`}
              </option>
            ))}
          </select>

          <select
            value={form.to_user_id}
            onChange={(event) => handleChange('to_user_id', event.target.value)}
          >
            <option value="">Kime seç</option>
            {users.map((user) => (
              <option key={user.id} value={user.id}>
                {user.full_name || user.email || `User ${user.id}`}
              </option>
            ))}
          </select>

          <select
            value={form.project_id}
            onChange={(event) => handleChange('project_id', event.target.value)}
          >
            <option value="">Proje seç</option>
            {projects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>

          <select
            value={form.sprint_id}
            onChange={(event) => handleChange('sprint_id', event.target.value)}
          >
            <option value="">Sprint seç</option>
            {filteredSprints.map((sprint) => (
              <option key={sprint.id} value={sprint.id}>
                {sprint.name}
              </option>
            ))}
          </select>

          <select
            value={form.task_id}
            onChange={(event) => handleChange('task_id', event.target.value)}
          >
            <option value="">Task seç</option>
            {filteredTasks.map((task) => (
              <option key={task.id} value={task.id}>
                {task.title}
              </option>
            ))}
          </select>
        </div>

        <div className="report-file-upload">
          <label>
            Dosya ekle
            <input type="file" multiple onChange={handleFiles} />
          </label>

          {form.files.length > 0 && (
            <div className="report-file-list">
              {form.files.map((file) => (
                <div key={file.name} className="list-row">
                  <strong>{file.name}</strong>
                  <span>{Math.round(file.size / 1000)} KB</span>
                  <button
                    type="button"
                    className="text-button"
                    onClick={() => removeFile(file.name)}
                  >
                    Kaldır
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="panel editor-shell">
        <div className="panel-head">
          <strong>Report editor</strong>
        </div>

        <div className="editor-toolbar">
          <button
            type="button"
            className="ghost-button"
            onClick={() => exec('bold')}
          >
            B
          </button>

          <button
            type="button"
            className="ghost-button"
            onClick={() => exec('italic')}
          >
            I
          </button>

          <button
            type="button"
            className="ghost-button"
            onClick={() => exec('underline')}
          >
            U
          </button>

          <button
            type="button"
            className="ghost-button"
            onClick={() => exec('insertUnorderedList')}
          >
            • List
          </button>

          <button
            type="button"
            className="ghost-button"
            onClick={() => exec('insertOrderedList')}
          >
            1. List
          </button>
        </div>

        <div
          ref={editorRef}
          className="editor-area"
          contentEditable
          suppressContentEditableWarning
        >
          <p>Buraya rapor metnini yaz...</p>
        </div>

        <button
          type="button"
          className="ghost-button"
          onClick={handleSaveReport}
          disabled={createReportMutation.isPending}
        >
          {createReportMutation.isPending ? 'Kaydediliyor...' : 'Raporu kaydet'}
        </button>

        {createReportMutation.isSuccess && (
          <p className="success-message">Rapor kaydedildi.</p>
        )}

        {createReportMutation.isError && (
          <p className="error-message">
            Rapor kaydedilemedi: {createReportMutation.error.message}
          </p>
        )}
      </div>
    </section>
  )
}