"""
Flask API endpoints for the AcademicAssistant Offline.
Provides REST API for chat, sessions, and document management.
"""

from flask import Blueprint, request, jsonify, Response, stream_with_context
from app.ollama_client import get_ollama_client
from app.session_manager import get_session_manager
from app.rag_engine import get_rag_engine
import json


# Create API blueprint
api_bp = Blueprint('api', __name__)


# ==================== System Status ====================

@api_bp.route('/status', methods=['GET'])
def get_status():
    """Get system status and health check."""
    try:
        client = get_ollama_client()
        ollama_ready = client.is_ready()
        models = client.get_available_models() if ollama_ready else []
        
        return jsonify({
            "status": "online" if ollama_ready else "ollama_offline",
            "ollama_ready": ollama_ready,
            "models": models,
            "current_model": client.model
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500


@api_bp.route('/models', methods=['GET'])
def get_models():
    """Get available Ollama models."""
    try:
        client = get_ollama_client()
        models = client.get_available_models()
        return jsonify({"models": models})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ==================== Chat ====================

@api_bp.route('/chat', methods=['POST'])
def chat():
    """Send a chat message and get a streaming response."""
    data = request.get_json()
    
    message = data.get('message', '')
    session_id = data.get('session_id')
    use_rag = data.get('use_rag', True)
    
    if not message:
        return jsonify({"error": "Message is required"}), 400
    
    # Get session or create new one
    session_mgr = get_session_manager()
    if session_id:
        session = session_mgr.get_session(session_id)
        if not session:
            session = session_mgr.create_session()
    else:
        session = session_mgr.create_session()
    
    # Add user message to session
    session_mgr.add_message(session.session_id, "user", message)
    
    # Build context with RAG if enabled
    context = ""
    if use_rag:
        rag_engine = get_rag_engine()
        search_results = rag_engine.search(message, top_k=3)
        if search_results:
            context = "Relevant information from your documents:\n\n"
            for result in search_results:
                context += f"--- From {result['filename']} ---\n{result['content']}\n\n"
    
    # Build messages for LLM
    messages = session.get_messages_for_llm()
    
    # Add system prompt with context
    system_prompt = """You are AcademicAssistant, a helpful AI assistant for research and academic success. 
You excel at explaining complex concepts, helping with research papers, answering academic questions, 
and assisting with learning. Provide clear, accurate, and well-structured responses.
"""
    
    if context:
        system_prompt += f"\n\n{context}"
    
    # Add system message at the beginning
    messages.insert(0, {"role": "system", "content": system_prompt})
    
    # Stream the response
    def generate():
        client = get_ollama_client()
        full_response = ""
        
        for chunk in client.chat(messages, stream=True):
            full_response += chunk
            yield f"data: {json.dumps({'chunk': chunk})}\n\n"
        
        # Add assistant message to session
        session_mgr.add_message(session.session_id, "assistant", full_response)
        
        # Send final message with session info
        yield f"data: {json.dumps({'done': True, 'session_id': session.session_id})}\n\n"
    
    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive'
        }
    )


@api_bp.route('/chat/simple', methods=['POST'])
def chat_simple():
    """Non-streaming chat endpoint."""
    data = request.get_json()
    
    message = data.get('message', '')
    session_id = data.get('session_id')
    use_rag = data.get('use_rag', True)
    
    if not message:
        return jsonify({"error": "Message is required"}), 400
    
    # Get session or create new one
    session_mgr = get_session_manager()
    if session_id:
        session = session_mgr.get_session(session_id)
        if not session:
            session = session_mgr.create_session()
    else:
        session = session_mgr.create_session()
    
    # Add user message to session
    session_mgr.add_message(session.session_id, "user", message)
    
    # Build context with RAG if enabled
    context = ""
    if use_rag:
        rag_engine = get_rag_engine()
        search_results = rag_engine.search(message, top_k=3)
        if search_results:
            context = "Relevant information from your documents:\n\n"
            for result in search_results:
                context += f"--- From {result['filename']} ---\n{result['content']}\n\n"
    
    # Build messages for LLM
    messages = session.get_messages_for_llm()
    
    # Add system prompt with context
    system_prompt = """You are AcademicAssistant, a helpful AI assistant for research and academic success. 
You excel at explaining complex concepts, helping with research papers, answering academic questions, 
and assisting with learning. Provide clear, accurate, and well-structured responses.
"""
    
    if context:
        system_prompt += f"\n\n{context}"
    
    messages.insert(0, {"role": "system", "content": system_prompt})
    
    # Get response
    client = get_ollama_client()
    response = ""
    
    for chunk in client.chat(messages, stream=False):
        response += chunk
    
    # Add assistant message to session
    session_mgr.add_message(session.session_id, "assistant", response)
    
    return jsonify({
        "response": response,
        "session_id": session.session_id
    })


# ==================== Sessions ====================

@api_bp.route('/sessions', methods=['GET'])
def get_sessions():
    """Get all conversation sessions."""
    session_mgr = get_session_manager()
    sessions = session_mgr.get_all_sessions()
    
    return jsonify({
        "sessions": [
            {
                "session_id": s.session_id,
                "title": s.title,
                "message_count": len(s.messages),
                "created_at": s.created_at,
                "updated_at": s.updated_at
            }
            for s in sessions
        ]
    })


@api_bp.route('/sessions', methods=['POST'])
def create_session():
    """Create a new conversation session."""
    session_mgr = get_session_manager()
    data = request.get_json() or {}
    title = data.get('title', 'New Conversation')
    
    session = session_mgr.create_session(title=title)
    
    return jsonify({
        "session_id": session.session_id,
        "title": session.title
    })


@api_bp.route('/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    """Get a specific session's messages."""
    session_mgr = get_session_manager()
    session = session_mgr.get_session(session_id)
    
    if not session:
        return jsonify({"error": "Session not found"}), 404
    
    return jsonify({
        "session_id": session.session_id,
        "title": session.title,
        "messages": [msg.to_dict() for msg in session.messages],
        "created_at": session.created_at,
        "updated_at": session.updated_at
    })


@api_bp.route('/sessions/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """Delete a session."""
    session_mgr = get_session_manager()
    success = session_mgr.delete_session(session_id)
    
    if success:
        return jsonify({"message": "Session deleted"})
    return jsonify({"error": "Session not found"}), 404


@api_bp.route('/sessions/<session_id>/title', methods=['PUT'])
def update_session_title(session_id):
    """Update session title."""
    session_mgr = get_session_manager()
    data = request.get_json()
    title = data.get('title', 'Untitled')
    
    session_mgr.update_session_title(session_id, title)
    
    return jsonify({"message": "Title updated"})


# ==================== Documents (RAG) ====================

@api_bp.route('/documents', methods=['GET'])
def get_documents():
    """Get all uploaded documents."""
    rag_engine = get_rag_engine()
    documents = rag_engine.get_all_documents()
    
    return jsonify({"documents": documents})


@api_bp.route('/documents', methods=['POST'])
def upload_document():
    """Upload a new document."""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Allowed extensions
    allowed = {'.txt', '.md', '.pdf', '.json', '.csv'}
    ext = '.' + file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    
    if ext not in allowed:
        return jsonify({"error": f"File type not allowed. Allowed: {', '.join(allowed)}"}), 400
    
    rag_engine = get_rag_engine()
    doc = rag_engine.add_document(file, file.filename)
    
    return jsonify({
        "message": "Document uploaded successfully",
        "document": doc.to_dict()
    })


@api_bp.route('/documents/<doc_id>', methods=['DELETE'])
def delete_document(doc_id):
    """Delete a document."""
    rag_engine = get_rag_engine()
    success = rag_engine.delete_document(doc_id)
    
    if success:
        return jsonify({"message": "Document deleted"})
    return jsonify({"error": "Document not found"}), 404


@api_bp.route('/documents/search', methods=['POST'])
def search_documents():
    """Search documents for relevant content."""
    data = request.get_json()
    query = data.get('query', '')
    
    if not query:
        return jsonify({"error": "Query is required"}), 400
    
    rag_engine = get_rag_engine()
    results = rag_engine.search(query, top_k=data.get('top_k', 5))
    
    return jsonify({"results": results})