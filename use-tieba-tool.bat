@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-tieba-tool.ps1"
endlocal
