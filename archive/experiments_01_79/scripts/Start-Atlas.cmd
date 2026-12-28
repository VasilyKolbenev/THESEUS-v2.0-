@echo off
cd /d "%~dp0"
python -B lab.py --atlas
if errorlevel 1 pause
