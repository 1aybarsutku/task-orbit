const fallbackApiBase = `http://${window.location.hostname}:8001/api`
const configuredApiBase = import.meta.env.VITE_API_BASE_URL
const API_BASE = configuredApiBase || fallbackApiBase

function clearAuthAndReload() {
  localStorage.removeItem("access_token")
  localStorage.removeItem("refresh_token")
  localStorage.removeItem("auth_user")
  window.location.reload()
}

function getAuthHeaders(extraHeaders = {}, isFormData = false) {
  const token = localStorage.getItem("access_token")

  return {
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...extraHeaders,
  }
}

async function request(path, options = {}) {
  const isFormData = options.body instanceof FormData

  let response

  const requestOptions = {
    method: options.method || "GET",
    headers: getAuthHeaders(options.headers || {}, isFormData),
    body: options.body,
  }

  try {
    response = await fetch(`${API_BASE}${path}`, requestOptions)
  } catch {
    if (configuredApiBase === "/api") {
      try {
        response = await fetch(`${fallbackApiBase}${path}`, requestOptions)
      } catch {
        throw new Error(`API is unreachable (${fallbackApiBase})`)
      }
    } else {
      throw new Error(`API is unreachable (${API_BASE})`)
    }
  }

  if (!response.ok) {
    const text = await response.text()

    if (response.status === 401) {
      clearAuthAndReload()
      return null
    }

    throw new Error(text || "Request failed")
  }

  if (response.status === 204) return null

  const contentType = response.headers.get("content-type") || ""

  if (contentType.includes("application/json")) {
    return response.json()
  }

  return response.text()
}

/* AUTH */

export async function loginUser(payload) {
  return request(`/auth/login`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

export async function registerUser(payload) {
  return request(`/auth/register`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

/* SNAPSHOT */

export async function getWorkspaceSnapshot() {
  const authUser = JSON.parse(localStorage.getItem("auth_user") || "null")

  const [tasks, teams, projects, sprints, boards] = await Promise.all([
    getTasks().catch(() => []),
    getTeams().catch(() => []),
    getProjects().catch(() => []),
    getSprints().catch(() => []),
    getBoards().catch(() => []),
  ])

  const totalTasks = tasks.length
  const completedTasks = tasks.filter((task) => task.status === "done").length

  return {
    workspace: {
      name: "Task Orbit",
      notifications: [],
    },
    currentUser: {
      full_name: authUser?.full_name || "User",
      email: authUser?.email || "",
      initials:
        authUser?.full_name
          ?.split(" ")
          .map((part) => part[0])
          .join("")
          .slice(0, 2)
          .toUpperCase() || "NA",
    },
    dashboard: {
      total_tasks: totalTasks,
      completed_tasks: completedTasks,
      active_sprints: sprints.filter((sprint) => sprint.status === "active")
        .length,
      total_projects: projects.length,
      active_tasks: tasks.filter((task) => task.status !== "done").length,
      overdue_tasks: tasks.filter((task) => task.due_date).length,
      sprint_progress:
        totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0,
    },
    boards: boards || [],
    projects: projects || [],
    sprints: sprints || [],
    tasks: tasks || [],
    members: teams || [],
    statusBreakdown: [],
    weeklyActivity: [],
    commentsByTask: {},
    attachmentsByTask: {},
    activityByTask: {},
    notifications: [],
  }
}

/* USERS */

export async function getUsers() {
  return request(`/users/`)
}

/* TASKS */

export async function getTasks(params = {}) {
  const query = new URLSearchParams()

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.append(key, value)
    }
  })

  const suffix = query.toString() ? `?${query.toString()}` : ""
  return request(`/tasks/${suffix}`)
}

export async function getTask(taskId) {
  return request(`/tasks/${taskId}`)
}

export async function createTask(payload) {
  return request(`/tasks/`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

export async function updateTask(taskId, payload) {
  return request(`/tasks/${taskId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  })
}

export async function updateTaskStatus(taskId, status) {
  return request(`/tasks/${taskId}/status`, {
    method: "PUT",
    body: JSON.stringify({ status }),
  })
}

/* TEAMS */

export async function getTeams() {
  return request(`/teams/`)
}

export async function createTeam(payload) {
  return request(`/teams/`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

/* PROJECTS */

export async function getProjects(search = "") {
  const suffix = search ? `?search=${encodeURIComponent(search)}` : ""
  return request(`/projects/${suffix}`)
}

export async function createProject(payload) {
  return request(`/projects/`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

/* SPRINTS */

export async function getSprints(params = {}) {
  const query = new URLSearchParams()

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.append(key, value)
    }
  })

  const suffix = query.toString() ? `?${query.toString()}` : ""
  return request(`/sprints/${suffix}`)
}

export async function createSprint(payload) {
  return request(`/sprints/`, {
    method: "POST",
    body: JSON.stringify(payload),
  })
}

/* BOARDS */

export async function getBoards() {
  return request(`/boards/`)
}

/* REPORTS */

export async function getReports() {
  return request(`/reports/`)
}

export async function createReport(payload) {
  const formData = new FormData()

  formData.append("title", payload.title || "Untitled report")
  formData.append("content", payload.content || "")
  formData.append("from_user_id", payload.from_user_id)
  formData.append("to_user_id", payload.to_user_id)

  if (payload.project_id) formData.append("project_id", payload.project_id)
  if (payload.sprint_id) formData.append("sprint_id", payload.sprint_id)
  if (payload.task_id) formData.append("task_id", payload.task_id)

  ;(payload.files || []).forEach((file) => {
    formData.append("files", file)
  })

  return request(`/reports/`, {
    method: "POST",
    body: formData,
  })
}

/* FILES */

export async function getFiles() {
  return request(`/files/`)
}

export async function uploadFiles(payload) {
  const formData = new FormData()

  formData.append("note", payload.note || "")

  if (payload.to_user_id) formData.append("to_user_id", payload.to_user_id)
  if (payload.project_id) formData.append("project_id", payload.project_id)
  if (payload.sprint_id) formData.append("sprint_id", payload.sprint_id)
  if (payload.task_id) formData.append("task_id", payload.task_id)

  ;(payload.files || []).forEach((file) => {
    formData.append("files", file)
  })

  return request(`/files/`, {
    method: "POST",
    body: formData,
  })
}
