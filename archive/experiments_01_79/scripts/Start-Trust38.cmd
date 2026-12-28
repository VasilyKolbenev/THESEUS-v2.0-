@echo off
cd /d "%~dp0"
python -B lab.py --trust38
if errorlevel 1 pause
