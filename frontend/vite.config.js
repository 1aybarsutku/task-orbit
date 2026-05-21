import { defineConfig, loadEnv } from 'vite'
import react, { reactCompilerPreset } from '@vitejs/plugin-react'
import babel from '@rolldown/plugin-babel'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '..', '')
  const backendHost = env.BACKEND_HOST || '127.0.0.1'
  const backendPort = env.BACKEND_PORT || '8001'
  const frontendHost = env.FRONTEND_HOST || '127.0.0.1'
  const frontendPort = Number(env.FRONTEND_PORT || '5173')
  const backendTarget = `http://${backendHost}:${backendPort}`

  return {
    envDir: '..',
    plugins: [
      react(),
      babel({ presets: [reactCompilerPreset()] })
    ],
    server: {
      host: frontendHost,
      port: frontendPort,
      proxy: {
        '/api': backendTarget,
      },
    },
  }
})
