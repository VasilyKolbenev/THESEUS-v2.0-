@echo off
cd /d "%~dp0"
python -B lab.py --mirror47
if errorlevel 1 pause
