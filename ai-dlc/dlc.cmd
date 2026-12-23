@echo off
rem Runs the helper with whichever Python is installed. Usage: ai-dlc\dlc.cmd <command> ...
where python >nul 2>nul && goto :usepython
where py >nul 2>nul && goto :usepy
echo Python 3.9+ was not found. Install it from python.org. 1>&2
exit /b 9009
:usepython
python "%~dp0tools\dlc.py" %*
exit /b %errorlevel%
:usepy
py -3 "%~dp0tools\dlc.py" %*
exit /b %errorlevel%
