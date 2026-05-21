const slices = ['#f59e0b', '#38bdf8', '#fb7185', '#34d399', '#a78bfa']

export function StatusPie({ data }) {
  const total = data.reduce((sum, item) => sum + item.value, 0) || 1
  const gradient = data
    .reduce(
      (result, item, index) => {
        const start = Math.round((result.offset / total) * 360)
        const nextOffset = result.offset + item.value
        const end = Math.round((nextOffset / total) * 360)

        return {
          offset: nextOffset,
          segments: [
            ...result.segments,
            `${slices[index % slices.length]} ${start}deg ${end}deg`,
          ],
        }
      },
      { offset: 0, segments: [] },
    )
    .segments.join(', ')

  return (
    <article className="panel">
      <div className="panel-head">
        <strong>Status mix</strong>
        <span>Pie chart</span>
      </div>

      <div className="status-pie-wrap">
        <div className="status-pie" style={{ background: `conic-gradient(${gradient})` }} />
        <div className="status-legend">
          {data.map((item, index) => (
            <div key={item.label} className="legend-item">
              <span className="legend-dot" style={{ backgroundColor: slices[index % slices.length] }} />
              <span>{item.label}</span>
              <strong>{item.value}</strong>
            </div>
          ))}
        </div>
      </div>
    </article>
  )
}
