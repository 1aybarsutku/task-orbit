export function MetricCard({ label, value, tone, loading }) {
  return (
    <article className={`metric-card tone-${tone}`}>
      <span className="eyebrow">{label}</span>
      <strong>{loading ? '...' : value}</strong>
    </article>
  )
}
