@echo off
setlocal
cd /d %~dp0

if exist ".env" (
  for /f "usebackq tokens=1,* delims== eol=#" %%A in (".env") do (
    if not "%%A"=="" set "%%A=%%B"
  )
)

if "%BACKEND_HOST%"=="" set "BACKEND_HOST=127.0.0.1"
if "%BACKEND_PORT%"=="" set "BACKEND_PORT=8001"
if "%FRONTEND_HOST%"=="" set "FRONTEND_HOST=127.0.0.1"
if "%FRONTEND_PORT%"=="" set "FRONTEND_PORT=5173"

start cmd /k "python -m uvicorn app.main:app --reload --host %BACKEND_HOST% --port %BACKEND_PORT%"
start cmd /k "cd frontend && npm run dev -- --host %FRONTEND_HOST% --port %FRONTEND_PORT%"
