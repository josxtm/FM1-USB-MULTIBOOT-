@echo off
setlocal
if defined FM1_BOOTSTRAP_PYTHON goto explicit
py -3.12 -I "%~dp0instalar.py" start %*
exit /b %errorlevel%
:explicit
"%FM1_BOOTSTRAP_PYTHON%" -I "%~dp0instalar.py" start %*
exit /b %errorlevel%
