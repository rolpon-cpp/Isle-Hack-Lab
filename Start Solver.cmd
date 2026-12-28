@echo off
rem This script was written by Claude Opus 5.6.
rem AI disclaimer: this file was written by an AI model (Claude Opus 5.6 by Anthropic) under the direction of a person. It can contain mistakes and comes without warranty.
title Isle Hack Lab
cd /d "%~dp0"
if exist ".venv\ready.txt" goto run

set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys" >nul 2>nul && set "PY=python"
if not defined PY goto nopython

echo First start: setting things up. This takes a minute and needs the internet.
%PY% -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed
echo ok> ".venv\ready.txt"
cls

:run
".venv\Scripts\python.exe" solver\main.py %*
pause
exit /b

:nopython
echo Python is missing. Get it from https://www.python.org/downloads/
echo and tick "Add python.exe to PATH" while installing. Then start this file again.
pause
exit /b 1

:failed
echo.
echo Setting up did not work. The lines above say why. Start this file again to retry.
pause
exit /b 1
