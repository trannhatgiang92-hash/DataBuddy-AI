@echo off
REM Start DataBuddy-AI scanner with Python from the active environment
SETLOCAL
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)
python main.py
ENDLOCAL
