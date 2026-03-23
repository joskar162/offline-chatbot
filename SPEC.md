# Offline AI Chatbot for Research & Academic Success

## Project Overview
- **Project Name**: AcademicAssistant Offline
- **Type**: Cross-platform local AI chatbot
- **Core Functionality**: Offline LLM-powered assistant for research and academic tasks without internet dependency
- **Target Users**: Students, researchers, academics needing offline AI assistance

## System Architecture

```mermaid
graph TB
    subgraph Client Layer
        WC[Web Interface<br/>HTML/CSS/JS]
        MA[Mobile Adapter]
    end
    
    subgraph API Layer
        FA[Flask API Server<br/>Port 5000]
        SA[Session Manager]
        DC[Document Controller]
    end
    
    subgraph AI Engine
        OL[Ollama Server<br/>Port 11434]
        LM[LLM Model<br/>Llama 3.2 7B]
        EB[Embeddings Model<br/>nomic-embed-text]
    end
    
    subgraph Data Layer
        VH[Vector Store<br/>Chroma DB]
        CH[Conversation History<br/>JSON Storage]
        DF[Document Files<br/>PDF/TXT/MD]
    end
    
    WC --> FA
    MA --> FA
    FA --> OL
    FA --> SA
    FA --> DC
    DC --> VH
    DC --> DF
    OL --> LM
    OL --> EB
    SA --> CH
```

## Technology Stack

| Component | Technology | Rationale |
|-----------|------------|-----------|
| LLM Runtime | Ollama | Cross-platform, efficient, easy setup |
| LLM Model | Llama 3.2 7B | Good balance of quality vs resource usage |
| Embeddings | nomic-embed-text | High-quality, runs on CPU |
| Vector DB | Chroma | Lightweight, embedded, Python-native |
| Web Framework | Flask | Lightweight, Python-native, easy to deploy |
| Frontend | Vanilla HTML/CSS/JS | No build steps, works everywhere |

## Hardware Requirements (Met by Mid-Range)

- **RAM**: 8-16GB (Ollama loads model into RAM)
- **Storage**: 10GB+ for model + documents
- **GPU**: Optional (CPU inference supported, slower but functional)

## Key Features

### 1. Core Chat Functionality
- Real-time streaming responses
- Conversation history persistence
- Multiple chat sessions
- Markdown rendering for code/formulas

### 2. Research Capabilities
- **Document Upload**: PDF, TXT, MD files
- **RAG (Retrieval-Augmented Generation)**: Query uploaded documents
- **Citation Helper**: Help with academic citations

### 3. Academic Tools
- Code explanation and debugging help
- Concept explanation and tutoring
- Literature review assistance
- Writing aid for papers

## File Structure

```
/offline-chatbot/
├── SPEC.md                    # This specification
├── README.md                  # Setup instructions
├── requirements.txt           # Python dependencies
├── setup.sh                   # Linux/Mac setup script
├── setup.bat                  # Windows setup script
├── run.sh                     # Linux/Mac startup
├── run.bat                    # Windows startup
├── app/
│   ├── __init__.py
│   ├── api.py                 # Flask API endpoints
│   ├── ollama_client.py       # Ollama integration
│   ├── rag_engine.py         # Document RAG system
│   ├── session_manager.py    # Chat history management
│   └── config.py              # Configuration
├── templates/
│   └── index.html            # Web interface
└── data/
    ├── conversations/        # Stored conversations
    └── documents/            # Uploaded research docs
```

## Implementation Priority

1. **Phase 1**: Basic Ollama setup + Flask API + Web UI
2. **Phase 2**: Conversation history and session management
3. **Phase 3**: Document upload and RAG capability
4. **Phase 4**: Cross-platform packaging and optimization

## Model Selection

For mid-range hardware (8-16GB RAM), we recommend:
- **Primary Model**: `llama3.2:7b` - Best quality/performance balance
- **Fallback**: `llama3.2:3b` - If 7B too slow
- **Embeddings**: `nomic-embed-text` - Efficient CPU embeddings

## Security Considerations

- All data stays local (no cloud calls)
- No telemetry or external connections
- Documents stored in local filesystem only
- Optional password protection for web interface