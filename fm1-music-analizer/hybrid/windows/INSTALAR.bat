@echo off
setlocal
if defined FM1_BOOTSTRAP_PYTHON goto explicit
py -3.12 -I "%~dp0instalar.py" setup %*
set "RESULT=%errorlevel%"
if "%~1"=="" pause
exit /b %RESULT%
:explicit
"%FM1_BOOTSTRAP_PYTHON%" -I "%~dp0instalar.py" setup %*
exit /b %errorlevel%
