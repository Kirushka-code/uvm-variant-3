@echo off
cd /d "%~dp0"
if /i "%~1"=="test" (
    python -m unittest discover -s tests -v
) else (
    python -m src.%*
)
exit /b %errorlevel%
