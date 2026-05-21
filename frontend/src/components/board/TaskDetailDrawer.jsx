export function TaskDetailDrawer({
  task,
  members = [],
  sprint,
  comments = [],
  attachments = [],
  activity = [],
  onClose,
}) {
  const assignee = members.find((member) => member.id === task?.assigned_to)

  return (
    <aside
      className={`task-drawer ${task ? 'open' : ''}`}
      aria-hidden={!task}
    >
      <div className="drawer-head">
        <div>
          <p className="eyebrow">Task detail</p>
          <strong>{task?.title || 'Select a task'}</strong>
        </div>

        <button
          type="button"
          className="ghost-button"
          onClick={onClose}
        >
          Close
        </button>
      </div>

      {task ? (
        <div className="drawer-content">
          <section className="drawer-section">
            <p>{task.description || 'No description provided.'}</p>
          </section>

          <section className="detail-grid">
            <div className="detail-item">
              <span>Status</span>
              <strong>{task.status || 'Unknown'}</strong>
            </div>

            <div className="detail-item">
              <span>Assignee</span>
              <strong>{assignee?.full_name || 'Unassigned'}</strong>
            </div>

            <div className="detail-item">
              <span>Priority</span>
              <strong>{task.priority || 'None'}</strong>
            </div>

            <div className="detail-item">
              <span>Sprint</span>
              <strong>{sprint?.name || 'No sprint'}</strong>
            </div>

            <div className="detail-item">
              <span>Tags</span>
              <strong>
                {task.labels && task.labels.length > 0
                  ? task.labels.join(', ')
                  : 'No tags'}
              </strong>
            </div>

            <div className="detail-item">
              <span>Due date</span>
              <strong>{task.due_date || 'No due date'}</strong>
            </div>
          </section>

          <section className="drawer-stack">
            <article className="panel subtle">
              <div className="panel-head">
                <strong>Comments</strong>
                <span>{comments.length}</span>
              </div>

              <div className="list-stack">
                {comments.length > 0 ? (
                  comments.map((comment) => (
                    <div key={comment.id} className="list-row">
                      <strong>{comment.author}</strong>
                      <span>{comment.content}</span>
                    </div>
                  ))
                ) : (
                  <div className="list-row">
                    <span>No comments yet.</span>
                  </div>
                )}
              </div>
            </article>

            <article className="panel subtle">
              <div className="panel-head">
                <strong>Attachments</strong>
                <span>{attachments.length}</span>
              </div>

              <div className="list-stack">
                {attachments.length > 0 ? (
                  attachments.map((item) => (
                    <div key={item.id} className="list-row">
                      <strong>{item.file_name}</strong>
                      <span>{Math.round((item.file_size || 0) / 1000)} KB</span>
                    </div>
                  ))
                ) : (
                  <div className="list-row">
                    <span>No attachments.</span>
                  </div>
                )}
              </div>
            </article>

            <article className="panel subtle">
              <div className="panel-head">
                <strong>Activity log</strong>
                <span>{activity.length}</span>
              </div>

              <div className="list-stack">
                {activity.length > 0 ? (
                  activity.map((item) => (
                    <div key={item.id} className="list-row">
                      <span>{item.text}</span>
                    </div>
                  ))
                ) : (
                  <div className="list-row">
                    <span>No activity yet.</span>
                  </div>
                )}
              </div>
            </article>
          </section>
        </div>
      ) : (
        <div className="drawer-empty">
          <p>Select a task card to inspect status, sprint, comments and activity.</p>
        </div>
      )}
    </aside>
  )
}