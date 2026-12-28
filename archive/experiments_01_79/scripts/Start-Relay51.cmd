@echo off
cd /d "%~dp0"
python -B lab.py --relay51
if errorlevel 1 pause
