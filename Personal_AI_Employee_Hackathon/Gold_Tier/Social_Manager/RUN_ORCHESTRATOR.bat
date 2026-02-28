@echo off
echo ============================================================
echo Auto Post AI - Starting Orchestrator
echo ============================================================
echo.
echo IMPORTANT: Keep this window OPEN!
echo Do NOT close this window!
echo.
echo The browser will open automatically.
echo Login to LinkedIn when prompted.
echo.
echo ============================================================
echo.

cd /d "%~dp0"
python scripts\master_orchestrator.py

pause
