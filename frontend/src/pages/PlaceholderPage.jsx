export function PlaceholderPage({ title, totalItems, members }) {
  return (
    <section className="page placeholder-page">
      <div className="page-copy">
        <p className="eyebrow">{title}</p>
        <h2>{title} area is scaffolded and ready to expand.</h2>
        <p>
          The product shell, state layer and backend routes are already in place. This
          page can now be filled with tenant-aware CRUD screens without changing the
          overall architecture.
        </p>
      </div>

      <div className="placeholder-grid">
        <article className="placeholder-card">
          <span className="eyebrow">Current focus</span>
          <strong>{totalItems} items synced with the board state</strong>
        </article>
        <article className="placeholder-card">
          <span className="eyebrow">Team size</span>
          <strong>{members.length} members available for assignment</strong>
        </article>
      </div>
    </section>
  )
}
