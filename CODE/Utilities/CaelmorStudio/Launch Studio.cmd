@echo off
setlocal
cd /d "%~dp0"
where node.exe >nul 2>&1
if errorlevel 1 (
  echo Caelmor Studio needs Node.js 24 or later.
  goto failed
)
if not exist node_modules\vite\package.json (
  echo Installing Studio dependencies. Internet is required for first setup.
  call npm.cmd ci --no-audit --no-fund
  if errorlevel 1 goto failed
)
if not exist dist\index.html goto build
if not exist dist-server\server\main.js goto build
if /i "%~1"=="--build" goto build
goto start
:build
call npm.cmd run build
if errorlevel 1 goto failed
:start
node dist-server\server\main.js --open
if errorlevel 1 goto failed
exit /b 0
:failed
pause
exit /b 1
