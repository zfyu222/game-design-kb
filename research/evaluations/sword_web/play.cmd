@echo off
python -B "%~dp0trial.py" --play
if errorlevel 1 pause
