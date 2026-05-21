import { CSS } from '@dnd-kit/utilities'
import { useSortable } from '@dnd-kit/sortable'

export function TaskCard({ task, assignee, onOpen, sortable = true }) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({
    id: task.id,
    data: {
      type: 'task',
      task,
    },
    disabled: !sortable,
  })

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
  }

  const handleOpen = () => {
    if (!isDragging) {
      onOpen(task.id)
    }
  }

  return (
    <button
      ref={setNodeRef}
      style={style}
      className={`task-card ${isDragging ? 'dragging' : ''}`}
      type="button"
      onClick={handleOpen}
      {...attributes}
      {...listeners}
    >
      <div className="task-card-head">
        <strong>{task.title}</strong>
        <span className={`priority-pill priority-${task.priority}`}>
          {task.priority}
        </span>
      </div>

      <p>{task.description || 'No description'}</p>

      <div className="label-row">
        {(task.labels || []).map((label) => (
          <span key={label} className="task-label">
            {label}
          </span>
        ))}
      </div>

      <div className="task-card-foot">
        <span className="avatar-chip">{assignee?.initials || 'NA'}</span>
        <span>{task.due_date || 'No due date'}</span>
      </div>
    </button>
  )
}