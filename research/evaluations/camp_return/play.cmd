@echo off
python -B "%~dp0trial.py" --play P
if errorlevel 1 pause
