import { useEffect, useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { getWorkspaceSnapshot } from './api/workspaceApi'
import { AppShell } from './components/layout/AppShell'
import { useDarkMode } from './hooks/useDarkMode'
import { useWorkspaceStore } from './features/workspace/store/useWorkspaceStore'
import { AuthPage } from './pages/AuthPage'
import './App.css'

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(() => {
    return Boolean(localStorage.getItem('access_token'))
  })

  useEffect(() => {
    const savedTheme = localStorage.getItem('theme') || 'light'
    document.documentElement.setAttribute('data-theme', savedTheme)
  }, [])

  const hydrate = useWorkspaceStore((state) => state.hydrate)

  const workspaceQuery = useQuery({
    queryKey: ['workspace-snapshot'],
    queryFn: getWorkspaceSnapshot,
    enabled: isAuthenticated,
  })

  useEffect(() => {
    if (workspaceQuery.data) {
      hydrate(workspaceQuery.data)
    }
  }, [hydrate, workspaceQuery.data])

  if (!isAuthenticated) {
    return <AuthPage onAuthSuccess={() => setIsAuthenticated(true)} />
  }

  return <AppShell loading={workspaceQuery.isLoading} />
}

export default App