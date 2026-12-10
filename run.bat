@echo off
cd /d "%~dp0"
setlocal
set "PYTHON=py"
py -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if errorlevel 1 set "PYTHON=python"
if /i "%~1"=="test" (
    %PYTHON% -m unittest discover -s tests -v
) else (
    %PYTHON% -m src.%*
)
exit /b %errorlevel%
