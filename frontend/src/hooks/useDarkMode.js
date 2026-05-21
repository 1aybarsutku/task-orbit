import { useEffect } from 'react'

export function useDarkMode(theme) {
  useEffect(() => {
    const root = document.documentElement

    root.setAttribute('data-theme', theme)

    if (theme === 'dark') {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
  }, [theme])
}