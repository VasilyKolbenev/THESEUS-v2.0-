@echo off
cd /d "%~dp0"
python -B -X utf8 theseus_studio.py
if errorlevel 1 pause
