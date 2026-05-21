export function WeeklyActivityChart({ data }) {
  const maxValue = Math.max(...data.map((item) => item.count), 1)
  const formatLabel = (value) => {
    if (value.includes('-')) {
      return new Date(value).toLocaleDateString('en-US', { weekday: 'short' })
    }
    return value.slice(0, 3)
  }

  return (
    <article className="panel">
      <div className="panel-head">
        <strong>Weekly activity</strong>
        <span>Last 7 days</span>
      </div>

      <div className="activity-chart">
        {data.map((item) => (
          <div key={item.date} className="activity-bar-group">
            <div
              className="activity-bar"
              style={{ height: `${Math.max(18, (item.count / maxValue) * 100)}%` }}
            />
            <span>{formatLabel(item.date)}</span>
          </div>
        ))}
      </div>
    </article>
  )
}
