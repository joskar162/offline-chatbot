#!/bin/bash
# Setup script for Linux/Mac
# This script installs Ollama and the required LLM model

echo "=== AcademicAssistant Offline - Setup ==="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is required. Please install it first."
    exit 1
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo ""
    echo "Ollama is not installed. Installing..."
    echo "Run: curl -fsSL https://ollama.com/install.sh | sh"
    echo ""
    echo "After installing Ollama, run this script again."
    exit 1
fi

# Pull the LLM model
echo ""
echo "Pulling LLM model (llama3.2:7b)..."
echo "This may take several minutes on first run..."
ollama pull llama3.2:7b

# Pull embedding model
echo ""
echo "Pulling embedding model (nomic-embed-text)..."
ollama pull nomic-embed-text

echo ""
echo "=== Setup Complete ==="
echo ""
echo "To start the application:"
echo "  ./run.sh"
echo ""
echo "Then open http://localhost:5000 in your browser."