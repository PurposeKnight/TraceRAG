@echo off
setlocal
set "ROOT=%~dp0"

where powershell.exe >nul 2>&1
if %errorlevel%==0 (
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%run-local.ps1" %*
    exit /b %errorlevel%
)

where pwsh.exe >nul 2>&1
if %errorlevel%==0 (
    pwsh.exe -NoProfile -ExecutionPolicy Bypass -File "%ROOT%run-local.ps1" %*
    exit /b %errorlevel%
)

echo PowerShell was not found. Install Windows PowerShell or PowerShell 7.
exit /b 1
