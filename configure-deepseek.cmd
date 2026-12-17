@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" backend\cloud.py set flash
if errorlevel 1 goto done
echo Running one paid connection check using the local budget...
".venv\Scripts\python.exe" backend\cloud.py test
:done
pause
