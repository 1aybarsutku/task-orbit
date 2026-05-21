import { useDeferredValue } from 'react'
import { startTransition } from 'react'

import { BoardPage } from '../../pages/BoardPage'
import { DashboardPage } from '../../pages/DashboardPage'
import FilesPage from '../../pages/FilesPage'
import { PlaceholderPage } from '../../pages/PlaceholderPage'
import { TasksPage } from '../../pages/TasksPage'
import { TeamsPage } from '../../pages/TeamsPage'
import { ProjectsPage } from '../../pages/ProjectsPage'
import { ReportsPage } from '../../pages/ReportsPage'
import SettingsPage from '../../pages/SettingsPage'
import { SprintsPage } from '../../pages/SprintsPage'
import { TaskDetailDrawer } from '../board/TaskDetailDrawer'
import { Sidebar } from './Sidebar'
import { Topbar } from './Topbar'
import { useWorkspaceStore } from '../../features/workspace/store/useWorkspaceStore'
import { useBoardTaskMove } from '../../hooks/useBoardTaskMove'

const navigation = [
  'Dashboard',
  'Projects',
  'Boards',
  'Tasks',
  'Sprints',
  'Teams',
  'Files',
  'Reports',
  'Settings',
]

export function AppShell({ loading }) {
  const activePage = useWorkspaceStore((state) => state.activePage)
  const snapshot = useWorkspaceStore((state) => state.snapshot)
  const searchQuery = useWorkspaceStore((state) => state.searchQuery)
  const selectedTaskId = useWorkspaceStore((state) => state.selectedTaskId)
  const setActivePage = useWorkspaceStore((state) => state.setActivePage)
  const setSearchQuery = useWorkspaceStore((state) => state.setSearchQuery)
  const moveTask = useWorkspaceStore((state) => state.moveTask)
  const snapshotTasks = useWorkspaceStore((state) => state.snapshot?.tasks || [])
  const openTask = useWorkspaceStore((state) => state.openTask)
  const closeTask = useWorkspaceStore((state) => state.closeTask)
  const boardTaskMove = useBoardTaskMove()

  const deferredQuery = useDeferredValue(searchQuery || '')

  const safeSnapshot = snapshot || {
    workspace: { name: 'Task Orbit' },
    currentUser: { full_name: 'User', initials: 'NA' },
    boards: [],
    projects: [],
    sprints: [],
    tasks: [],
    members: [],
    commentsByTask: {},
    attachmentsByTask: {},
    activityByTask: {},
    notifications: [],
  }

  const filteredTasks = (safeSnapshot.tasks || []).filter((task) => {
    const haystack =
      `${task.title || ''} ${task.description || ''} ${((task.labels || []).join(' '))}`.toLowerCase()

    return haystack.includes(deferredQuery.toLowerCase())
  })

  const selectedTask =
    (safeSnapshot.tasks || []).find((task) => task.id === selectedTaskId) || null

  const selectedSprint =
    (safeSnapshot.sprints || []).find((item) => item.id === selectedTask?.sprint_id) || null

  const selectedComments = selectedTask
    ? safeSnapshot.commentsByTask?.[selectedTask.id] || []
    : []

  const selectedAttachments = selectedTask
    ? safeSnapshot.attachmentsByTask?.[selectedTask.id] || []
    : []

  const selectedActivity = selectedTask
    ? safeSnapshot.activityByTask?.[selectedTask.id] || []
    : []

  const handlePageChange = (page) => {
    startTransition(() => setActivePage(page))
  }

  const handleMoveTask = (taskId, status) => {
    const existingTask = snapshotTasks.find((task) => task.id === taskId)
    const previousStatus = existingTask?.status

    if (!existingTask || previousStatus === status) {
      return
    }

    moveTask(taskId, status)

    boardTaskMove.mutate(
      { taskId, status },
      {
        onError: () => {
          if (previousStatus) {
            moveTask(taskId, previousStatus)
          }
        },
      }
    )
  }

  const isBoardsPage = activePage === 'Boards'
  const isDrawerOpen = isBoardsPage && !!selectedTask

  return (
    <div
      className={`app-shell ${isBoardsPage ? 'boards-page' : ''} ${
        isDrawerOpen ? 'drawer-open' : 'drawer-closed'
      }`}
    >
      <Sidebar
        items={navigation}
        activePage={activePage}
        onSelect={handlePageChange}
        snapshot={safeSnapshot}
      />

      <div className="app-main">
        <Topbar
          workspace={safeSnapshot.workspace || { name: 'Task Orbit' }}
          currentUser={safeSnapshot.currentUser || {
            full_name: 'User',
            initials: 'NA',
          }}
          searchQuery={searchQuery || ''}
          onSearchChange={setSearchQuery}
        />

        <main className="page-region">
          {activePage === 'Dashboard' && (
            <DashboardPage snapshot={safeSnapshot} loading={loading} />
          )}

          {activePage === 'Boards' && (
            <BoardPage
              snapshot={safeSnapshot}
              tasks={filteredTasks}
              onOpenTask={openTask}
              onMoveTask={handleMoveTask}
            />
          )}

          {activePage === 'Tasks' && <TasksPage snapshot={safeSnapshot} />}
          {activePage === 'Teams' && <TeamsPage snapshot={safeSnapshot} />}
          {activePage === 'Projects' && <ProjectsPage snapshot={safeSnapshot} />}
          {activePage === 'Sprints' && <SprintsPage snapshot={safeSnapshot} />}
          {activePage === 'Reports' && <ReportsPage snapshot={safeSnapshot} />}
          {activePage === 'Files' && <FilesPage snapshot={safeSnapshot} />}
          {activePage === 'Settings' && <SettingsPage snapshot={safeSnapshot} />}

          {![
            'Dashboard',
            'Boards',
            'Tasks',
            'Teams',
            'Projects',
            'Sprints',
            'Reports',
            'Files',
            'Settings',
          ].includes(activePage) && (
            <PlaceholderPage
              title={activePage}
              totalItems={filteredTasks.length}
              members={safeSnapshot.members || []}
            />
          )}
        </main>
      </div>

      {isBoardsPage && (
        <TaskDetailDrawer
          task={selectedTask}
          members={safeSnapshot.members || []}
          sprint={selectedSprint}
          comments={selectedComments}
          attachments={selectedAttachments}
          activity={selectedActivity}
          onClose={closeTask}
        />
      )}
    </div>
  )
}
