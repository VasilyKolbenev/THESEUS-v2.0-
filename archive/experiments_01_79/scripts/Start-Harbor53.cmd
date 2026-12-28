@echo off
cd /d "%~dp0"
python -B lab.py --harbor53
if errorlevel 1 pause
