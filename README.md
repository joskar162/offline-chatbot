# AcademicAssistant Offline

An offline AI chatbot for research and academic success. Runs entirely on your local machine without requiring an internet connection after initial setup.

## ✨ Features

- **Offline Operation**: Works completely offline - no internet required after setup
- **Research Documents**: Upload PDF, TXT, and MD files for RAG-powered Q&A
- **Conversation History**: Persistent chat sessions stored locally
- **Cross-Platform**: Works on Linux, macOS, and Windows
- **Streaming Responses**: Real-time streaming AI responses
- **Academic Focus**: Optimized for research, writing, and learning tasks

## 🖥️ System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8 GB | 16 GB |
| Storage | 10 GB | 20 GB |
| CPU | Modern multi-core | Modern multi-core |
| GPU | Optional | NVIDIA 6GB+ (faster) |

## 🚀 Quick Start

### 1. Install Ollama

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows:**
Download from: https://ollama.com/download/windows

### 2. Pull the AI Model

```bash
ollama pull llama3.2:7b
```

### 3. Install Python Dependencies

```bash
# Linux/macOS
chmod +x setup.sh
./setup.sh

# Windows (run in Command Prompt)
setup.bat
```

### 4. Run the Application

```bash
# Linux/macOS
chmod +x run.sh
./run.sh

# Windows
run.bat
```

### 5. Open in Browser

Navigate to: http://localhost:5000

## 📖 Usage Guide

### Chat Interface
- Type your message in the text box and press Enter or click Send
- The AI will stream responses in real-time
- Multiple conversations are supported via the sidebar

### Document Upload (RAG)
1. Click the upload area in the sidebar
2. Select a PDF, TXT, or MD file
3. Enable "Use documents in responses" checkbox
4. Ask questions about your uploaded documents

### Switching Conversations
- Click "New Chat" to start a fresh conversation
- Click any session in the sidebar to switch
- Old conversations are saved and can be resumed

## 🔧 Configuration

### Changing the Model

Edit `app/config.py`:
```python
OLLAMA_MODEL = 'llama3.2:7b'  # or 'llama3.2:3b' for faster response
```

Available models:
- `llama3.2:7b` - Best quality (requires more RAM)
- `llama3.2:3b` - Faster, less memory
- `mistral:7b` - Good balance

### Environment Variables

```bash
# Linux/macOS
export OLLAMA_BASE_URL=http://localhost:11434
export OLLAMA_MODEL=llama3.2:7b
export FLASK_ENV=development

# Windows (Command Prompt)
set OLLAMA_BASE_URL=http://localhost:11434
set OLLAMA_MODEL=llama3.2:7b
```

## 📁 Project Structure

```
/offline-chatbot/
├── app/
│   ├── __init__.py      # Flask app setup
│   ├── api.py           # REST API endpoints
│   ├── config.py        # Configuration
│   ├── ollama_client.py # LLM communication
│   ├── rag_engine.py    # Document processing
│   └── session_manager.py # Chat history
├── templates/
│   └── index.html       # Web interface
├── data/
│   ├── conversations/   # Saved chat history
│   └── documents/       # Uploaded files
├── requirements.txt     # Python dependencies
├── setup.sh             # Linux/Mac setup
├── run.sh               # Linux/Mac startup
├── setup.bat            # Windows setup
├── run.bat              # Windows startup
└── README.md            # This file
```

## 🔍 Troubleshooting

### Ollama not running
```
Error: Cannot connect to Ollama
```
**Solution**: Run `ollama serve` in a separate terminal

### Model not found
```
Error: model not found
```
**Solution**: Run `ollama pull llama3.2:7b`

### Out of memory
```
Error: out of memory
```
**Solution**: Use a smaller model (llama3.2:3b) or close other applications

### Port 5000 in use
Edit `app/__init__.py` and change port to 5001 or another available port

## 🎓 Academic Use Cases

The assistant excels at:
- **Research**: Literature review, summarizing papers, finding relevant information
- **Writing**: Essay drafting, proofreading, citation help
- **Learning**: Explaining concepts, tutoring, answering questions
- **Coding**: Debugging, code review, algorithm explanation
- **Analysis**: Data interpretation, problem-solving

## 🔒 Privacy & Security

- All data stays on your local machine
- No telemetry or external connections
- Documents are stored in your local filesystem
- Conversations are saved locally in JSON format

## 📜 License

MIT License - Feel free to use and modify for your needs.