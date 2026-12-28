@echo off
cd /d "%~dp0"
python -B lab.py --bench40
if errorlevel 1 pause
