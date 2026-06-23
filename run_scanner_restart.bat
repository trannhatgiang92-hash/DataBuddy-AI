@echo off
REM Run DataBuddy-AI scanner and restart if it exits unexpectedly.
SETLOCAL
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)
:LOOP
python main.py
if %ERRORLEVEL% NEQ 0 (
    echo DataBuddy-AI exited with error %ERRORLEVEL%. Restarting in 15 seconds...
    timeout /t 15 /nobreak > nul
    goto LOOP
)
goto :EOF
ENDLOCAL
