@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
	py startup.py
	goto :eof
)

where python >nul 2>nul
if %errorlevel%==0 (
	python startup.py
	goto :eof
)

echo Python was not found on this PC.
pause
endlocal
