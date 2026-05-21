import { useState } from "react"
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { createTeam, getTeams } from "../api/workspaceApi"

export function TeamsPage() {
  const queryClient = useQueryClient()
  const [form, setForm] = useState({ name: "", description: "" })

  const teamsQuery = useQuery({
    queryKey: ["teams"],
    queryFn: getTeams,
  })

  const createTeamMutation = useMutation({
    mutationFn: createTeam,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["teams"] })
      setForm({ name: "", description: "" })
    },
  })

  const handleSubmit = (event) => {
    event.preventDefault()
    createTeamMutation.mutate(form)
  }

  return (
    <section className="page">
      <div className="page-copy">
        <p className="eyebrow">Teams</p>
        <h2>Create teams and keep task ownership organized.</h2>
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Create team</strong>
        </div>

        <form className="form-grid" onSubmit={handleSubmit}>
          <input
            placeholder="Team name"
            value={form.name}
            onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
            required
          />
          <textarea
            placeholder="Team description"
            value={form.description}
            onChange={(e) => setForm((prev) => ({ ...prev, description: e.target.value }))}
          />
          <button type="submit" className="ghost-button">
            Create team
          </button>
        </form>
      </div>

      <div className="panel">
        <div className="panel-head">
          <strong>Teams</strong>
          <span>{teamsQuery.data?.length || 0}</span>
        </div>

        <div className="list-stack">
          {(teamsQuery.data || []).map((team) => (
            <div key={team.id} className="list-row">
              <strong>{team.name}</strong>
              <span>{team.description || "No description"}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}