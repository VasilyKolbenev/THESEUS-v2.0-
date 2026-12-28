@echo off
cd /d "%~dp0"
python -B -X utf8 -m nous.view70 --open
if errorlevel 1 pause
