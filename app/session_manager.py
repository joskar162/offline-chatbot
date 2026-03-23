"""
Session manager for handling conversation history and persistence.
Manages chat sessions, message storage, and retrieval.
"""

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class Message:
    """Represents a chat message."""
    
    def __init__(self, role: str, content: str, timestamp: Optional[str] = None):
        self.role = role  # 'user', 'assistant', or 'system'
        self.content = content
        self.timestamp = timestamp or datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Message':
        """Create from dictionary."""
        return cls(
            role=data.get('role', 'user'),
            content=data.get('content', ''),
            timestamp=data.get('timestamp')
        )


class Conversation:
    """Represents a chat conversation/session."""
    
    def __init__(self, session_id: str, title: str = "New Conversation"):
        self.session_id = session_id
        self.title = title
        self.messages: List[Message] = []
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()
    
    def add_message(self, role: str, content: str) -> Message:
        """Add a message to the conversation."""
        message = Message(role=role, content=content)
        self.messages.append(message)
        self.updated_at = datetime.now().isoformat()
        return message
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "title": self.title,
            "messages": [msg.to_dict() for msg in self.messages],
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Conversation':
        """Create from dictionary."""
        conv = cls(
            session_id=data.get('session_id', str(uuid.uuid4())),
            title=data.get('title', 'New Conversation')
        )
        conv.messages = [Message.from_dict(msg) for msg in data.get('messages', [])]
        conv.created_at = data.get('created_at', datetime.now().isoformat())
        conv.updated_at = data.get('updated_at', datetime.now().isoformat())
        return conv
    
    def get_messages_for_llm(self) -> List[Dict[str, str]]:
        """Get messages in format expected by LLM API."""
        return [{"role": msg.role, "content": msg.content} for msg in self.messages]


class SessionManager:
    """Manages chat sessions and their persistence."""
    
    def __init__(self, conversations_dir: str):
        """Initialize the session manager.
        
        Args:
            conversations_dir: Directory to store conversation JSON files
        """
        self.conversations_dir = Path(conversations_dir)
        self.conversations_dir.mkdir(parents=True, exist_ok=True)
        self._sessions: Dict[str, Conversation] = {}
        self._load_existing_sessions()
    
    def _load_existing_sessions(self):
        """Load existing session files from disk."""
        for file_path in self.conversations_dir.glob('*.json'):
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    conv = Conversation.from_dict(data)
                    self._sessions[conv.session_id] = conv
            except Exception:
                continue
    
    def _save_to_disk(self, session_id: str):
        """Save session to disk."""
        if session_id in self._sessions:
            file_path = self.conversations_dir / f"{session_id}.json"
            with open(file_path, 'w') as f:
                json.dump(self._sessions[session_id].to_dict(), f, indent=2)
    
    def create_session(self, title: str = "New Conversation") -> Conversation:
        """Create a new conversation session."""
        session_id = str(uuid.uuid4())
        conversation = Conversation(session_id=session_id, title=title)
        self._sessions[session_id] = conversation
        self._save_to_disk(session_id)
        return conversation
    
    def get_session(self, session_id: str) -> Optional[Conversation]:
        """Get a session by ID."""
        return self._sessions.get(session_id)
    
    def get_all_sessions(self) -> List[Conversation]:
        """Get all sessions, sorted by updated time."""
        sessions = list(self._sessions.values())
        sessions.sort(key=lambda x: x.updated_at, reverse=True)
        return sessions
    
    def add_message(self, session_id: str, role: str, content: str) -> Optional[Message]:
        """Add a message to a session."""
        if session_id in self._sessions:
            message = self._sessions[session_id].add_message(role, content)
            self._save_to_disk(session_id)
            return message
        return None
    
    def update_session_title(self, session_id: str, title: str):
        """Update the title of a session."""
        if session_id in self._sessions:
            self._sessions[session_id].title = title
            self._save_to_disk(session_id)
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            file_path = self.conversations_dir / f"{session_id}.json"
            if file_path.exists():
                file_path.unlink()
            return True
        return False
    
    def clear_all_sessions(self):
        """Delete all sessions."""
        self._sessions.clear()
        for file_path in self.conversations_dir.glob('*.json'):
            file_path.unlink()


# Singleton instance
_session_manager: Optional[SessionManager] = None


def get_session_manager() -> SessionManager:
    """Get or create the session manager singleton."""
    global _session_manager
    
    if _session_manager is None:
        from flask import current_app
        conversations_dir = current_app.config.get('CONVERSATIONS_DIR', 'data/conversations')
        _session_manager = SessionManager(conversations_dir)
    
    return _session_manager