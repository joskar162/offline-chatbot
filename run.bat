@echo off
REM Run script for Windows
REM Starts Ollama server and the Flask application

echo === Starting AcademicAssistant Offline ===
echo.

REM Check if Ollama is running
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /i "ollama.exe" >nul
if errorlevel 1 (
    echo Starting Ollama server...
    start "Ollama" ollama serve
    timeout /t 3 /nobreak >nul
)

REM Start Flask application
echo Starting Flask server...
python -m flask run --host=0.0.0.0 --port=5000