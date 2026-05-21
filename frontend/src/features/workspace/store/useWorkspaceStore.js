import { create } from 'zustand'

import { demoWorkspace } from '../mockData'

const getInitialTheme = () => window.localStorage.getItem('saas-theme') || 'dark'

export const useWorkspaceStore = create((set) => ({
  activePage: 'Dashboard',
  selectedTaskId: null,
  notificationsOpen: false,
  searchQuery: '',
  theme: getInitialTheme(),
  snapshot: demoWorkspace,
  hydrated: false,

  hydrate: (snapshot) =>
    set((state) => ({
      snapshot: state.hydrated ? state.snapshot : snapshot,
      hydrated: true,
    })),

  setActivePage: (page) => set({ activePage: page }),
  setSearchQuery: (value) => set({ searchQuery: value }),
  toggleNotifications: () => set((state) => ({ notificationsOpen: !state.notificationsOpen })),
  closeNotifications: () => set({ notificationsOpen: false }),
  openTask: (taskId) => set({ selectedTaskId: taskId }),
  closeTask: () => set({ selectedTaskId: null }),
  toggleTheme: () =>
    set((state) => {
      const nextTheme = state.theme === 'dark' ? 'light' : 'dark'
      window.localStorage.setItem('saas-theme', nextTheme)
      return { theme: nextTheme }
    }),
  moveTask: (taskId, status) =>
    set((state) => ({
      snapshot: {
        ...state.snapshot,
        tasks: state.snapshot.tasks.map((task) =>
          task.id === taskId ? { ...task, status } : task,
        ),
        activityByTask: {
          ...state.snapshot.activityByTask,
          [taskId]: [
            {
              id: Date.now(),
              text: `Task moved to ${status}`,
            },
            ...(state.snapshot.activityByTask[taskId] || []),
          ],
        },
      },
    })),
  markNotificationRead: (notificationId) =>
    set((state) => ({
      snapshot: {
        ...state.snapshot,
        notifications: state.snapshot.notifications.map((item) =>
          item.id === notificationId ? { ...item, is_read: true } : item,
        ),
      },
    })),
}))
