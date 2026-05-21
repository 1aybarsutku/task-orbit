import {
  DndContext,
  PointerSensor,
  closestCenter,
  useDraggable,
  useDroppable,
  useSensor,
  useSensors,
} from "@dnd-kit/core"
import { CSS } from "@dnd-kit/utilities"

function normalizeStatus(status) {
  const value = String(status || "").trim().toLowerCase()

  if (value === "in progress") return "in_progress"
  if (value === "to do") return "todo"

  return value.replace(/\s+/g, "_")
}

function normalizeColumns(columns) {
  return (columns || []).map((column) => {
    if (typeof column === "string") {
      const id = normalizeStatus(column)
      return { id, title: column }
    }

    return {
      id: normalizeStatus(column.id || column.title),
      title: column.title || column.id,
    }
  })
}

function DroppableColumn({ column, children, taskCount }) {
  const { setNodeRef, isOver } = useDroppable({
    id: `column:${column.id}`,
    data: { columnId: column.id },
  })

  return (
    <div ref={setNodeRef} className={`board-column ${isOver ? "is-over" : ""}`}>
      <div className="column-head">
        <h3>{column.title}</h3>
        <span>{taskCount}</span>
      </div>

      <div className="column-stack">{children}</div>
    </div>
  )
}

function DraggableTaskCard({ task, columnTitle, onOpenTask }) {
  const { attributes, listeners, setNodeRef, transform, isDragging } = useDraggable({
    id: `task:${task.id}`,
    data: {
      taskId: task.id,
      status: normalizeStatus(task.status),
    },
  })

  const style = {
    transform: transform ? CSS.Translate.toString(transform) : undefined,
    opacity: isDragging ? 0.4 : 1,
    cursor: "grab",
  }

  return (
    <div
      ref={setNodeRef}
      style={style}
      className="task-card"
      role={onOpenTask ? "button" : undefined}
      tabIndex={onOpenTask ? 0 : undefined}
      onClick={onOpenTask && !isDragging ? () => onOpenTask(task.id) : undefined}
      onKeyDown={
        onOpenTask
          ? (event) => {
              if (event.key === "Enter" || event.key === " ") {
                event.preventDefault()
                onOpenTask(task.id)
              }
            }
          : undefined
      }
      {...listeners}
      {...attributes}
    >
      <div className="task-card-head">
        <strong>{task.title}</strong>
        <span className={`priority-pill priority-${task.priority}`}>{task.priority}</span>
      </div>

      <p>{task.description || "No description"}</p>

      <div className="label-row">
        {(task.labels || []).map((label) => (
          <span key={label} className="task-label">
            {label}
          </span>
        ))}
      </div>

      <div className="task-card-foot">
        <span>{columnTitle}</span>
        <span>{task.due_date || "No due date"}</span>
      </div>
    </div>
  )
}

export default function KanbanBoard({ columns = [], tasks = [], onOpenTask, onMoveTask }) {
  const normalizedColumns = normalizeColumns(columns)
  const sensors = useSensors(
    useSensor(PointerSensor, {
      activationConstraint: { distance: 8 },
    })
  )

  const handleDragEnd = (event) => {
    const { active, over } = event

    if (!active || !over) return

    const activeTaskId = active.data.current?.taskId
    const fromStatus = active.data.current?.status
    const toStatus = String(over.id || "").replace("column:", "")

    if (!activeTaskId || !toStatus || !onMoveTask) return
    if (fromStatus === toStatus) return

    onMoveTask(activeTaskId, toStatus)
  }

  return (
    <DndContext sensors={sensors} collisionDetection={closestCenter} onDragEnd={handleDragEnd}>
      <div className="board-grid">
        {normalizedColumns.map((column) => {
          const columnTasks = tasks.filter(
            (task) => normalizeStatus(task.status) === column.id
          )

          return (
            <DroppableColumn key={column.id} column={column} taskCount={columnTasks.length}>
              {columnTasks.map((task) => (
                <DraggableTaskCard
                  key={task.id}
                  task={task}
                  columnTitle={column.title}
                  onOpenTask={onOpenTask}
                />
              ))}
            </DroppableColumn>
          )
        })}
      </div>
    </DndContext>
  )
}
