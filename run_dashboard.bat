@echo off
REM Start DataBuddy-AI Streamlit dashboard with Python from the active environment
SETLOCAL
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)
streamlit run dashboard.py
ENDLOCAL
