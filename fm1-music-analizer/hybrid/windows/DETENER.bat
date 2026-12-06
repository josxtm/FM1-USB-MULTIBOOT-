@echo off
setlocal
set "ROOT=%LOCALAPPDATA%\FM1Analyzer-WinExperimental"
if defined FM1_INSTALL_ROOT set "ROOT=%FM1_INSTALL_ROOT%"
"%ROOT%\venv\Scripts\python.exe" -I "%~dp0control.py" stop --root "%ROOT%" %*
exit /b %errorlevel%
