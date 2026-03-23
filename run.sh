#!/bin/bash
# Run script for Linux/Mac
# Starts Ollama server and the Flask application

echo "=== Starting AcademicAssistant Offline ==="
echo ""

# Start Ollama in background (if not already running)
if ! pgrep -x "ollama" > /dev/null; then
    echo "Starting Ollama server..."
    ollama serve &
    sleep 3
fi

# Start Flask application
echo "Starting Flask server..."
python3 -m flask run --host=0.0.0.0 --port=5000