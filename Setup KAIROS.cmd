@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pip install -e ".[dev]"
if errorlevel 1 (
  echo Setup failed. Check the error above.
  pause
  exit /b 1
)
echo Setup complete. Open Launch KAIROS.cmd.
pause

