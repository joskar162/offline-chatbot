@echo off
REM Setup script for Windows
REM This script installs the required Python dependencies

echo === AcademicAssistant Offline - Setup ===
echo.

REM Install Python dependencies
echo Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo Error installing dependencies
    pause
    exit /b 1
)

REM Check if Ollama is installed
where ollama >nul 2>nul
if errorlevel 1 (
    echo.
    echo Ollama is not installed.
    echo Download from: https://ollama.com/download/windows
    echo.
    echo After installing Ollama, run this script again.
    pause
    exit /b 1
)

REM Pull the LLM model
echo.
echo Pulling LLM model (llama3.2:7b)...
echo This may take several minutes on first run...
ollama pull llama3.2:7b

REM Pull embedding model
echo.
echo Pulling embedding model (nomic-embed-text)...
ollama pull nomic-embed-text

echo.
echo === Setup Complete ===
echo.
echo To start the application:
echo   run.bat
echo.
echo Then open http://localhost:5000 in your browser.
pause