"""
RAG (Retrieval-Augmented Generation) engine for document-based research.
Handles document upload, indexing, and semantic search.
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Optional
import json


class Document:
    """Represents an uploaded document."""
    
    def __init__(self, doc_id: str, filename: str, content: str, file_type: str):
        self.doc_id = doc_id
        self.filename = filename
        self.content = content
        self.file_type = file_type
        self.chunks: List[str] = []
        self.uploaded_at = None
    
    def to_dict(self) -> Dict:
        return {
            "doc_id": self.doc_id,
            "filename": self.filename,
            "file_type": self.file_type,
            "content": self.content[:500] + "..." if len(self.content) > 500 else self.content,
            "chunks": len(self.chunks),
            "uploaded_at": self.uploaded_at
        }


class SimpleRAGEngine:
    """A simplified RAG engine that works without Chroma for better compatibility.
    Uses text-based similarity for document retrieval.
    """
    
    def __init__(self, documents_dir: str):
        """Initialize the RAG engine.
        
        Args:
            documents_dir: Directory to store uploaded documents
        """
        self.documents_dir = Path(documents_dir)
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        self.documents: Dict[str, Document] = {}
        self._load_documents()
    
    def _load_documents(self):
        """Load existing documents from disk."""
        index_file = self.documents_dir / 'index.json'
        if index_file.exists():
            try:
                with open(index_file, 'r') as f:
                    index = json.load(f)
                    for doc_data in index.get('documents', []):
                        doc = Document(
                            doc_id=doc_data['doc_id'],
                            filename=doc_data['filename'],
                            content=doc_data['content'],
                            file_type=doc_data['file_type']
                        )
                        doc.chunks = doc_data.get('chunks', [])
                        doc.uploaded_at = doc_data.get('uploaded_at')
                        self.documents[doc.doc_id] = doc
            except Exception:
                pass
    
    def _save_index(self):
        """Save the document index to disk."""
        index_file = self.documents_dir / 'index.json'
        index = {
            "documents": [
                {
                    "doc_id": doc.doc_id,
                    "filename": doc.filename,
                    "content": doc.content,
                    "file_type": doc.file_type,
                    "chunks": doc.chunks,
                    "uploaded_at": doc.uploaded_at
                }
                for doc in self.documents.values()
            ]
        }
        with open(index_file, 'w') as f:
            json.dump(index, f, indent=2)
    
    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks."""
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk.strip())
            start = end - overlap
        
        return [c for c in chunks if c]
    
    def _extract_text_from_file(self, file_path: Path) -> str:
        """Extract text from a file based on its type."""
        file_type = file_path.suffix.lower()
        
        if file_type == '.txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        
        elif file_type == '.md':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        
        elif file_type == '.pdf':
            # Try using pypdf if available
            try:
                from pypdf import PdfReader
                reader = PdfReader(file_path)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
            except ImportError:
                # Fallback: return filename as placeholder
                return f"PDF file: {file_path.name}\n\nNote: Install pypdf to extract text content."
            except Exception:
                return f"PDF file: {file_path.name}\n\nError extracting content."
        
        else:
            # Default: read as text
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            except Exception:
                return f"File: {file_path.name}\n\nCould not read content."
    
    def add_document(self, file, filename: str) -> Document:
        """Add a new document from an uploaded file.
        
        Args:
            file: File object from request
            filename: Original filename
            
        Returns:
            Created Document
        """
        import uuid
        from datetime import datetime
        
        # Save file to documents directory
        doc_id = str(uuid.uuid4())
        file_ext = Path(filename).suffix
        stored_filename = f"{doc_id}{file_ext}"
        file_path = self.documents_dir / stored_filename
        
        # Save the uploaded file
        file.save(str(file_path))
        
        # Extract text content
        content = self._extract_text_from_file(file_path)
        
        # Create document
        doc = Document(
            doc_id=doc_id,
            filename=filename,
            content=content,
            file_type=file_ext
        )
        doc.chunks = self._chunk_text(content)
        doc.uploaded_at = datetime.now().isoformat()
        
        # Store and index
        self.documents[doc_id] = doc
        self._save_index()
        
        return doc
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """Search documents for relevant content.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of relevant document chunks with scores
        """
        query_lower = query.lower()
        results = []
        
        for doc in self.documents.values():
            # Simple keyword-based scoring
            for i, chunk in enumerate(doc.chunks):
                chunk_lower = chunk.lower()
                
                # Count keyword matches
                query_words = query_lower.split()
                score = sum(1 for word in query_words if word in chunk_lower)
                
                # Bonus for exact phrase match
                if query_lower in chunk_lower:
                    score += 5
                
                if score > 0:
                    results.append({
                        "doc_id": doc.doc_id,
                        "filename": doc.filename,
                        "chunk_index": i,
                        "content": chunk,
                        "score": score
                    })
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
    
    def get_document(self, doc_id: str) -> Optional[Document]:
        """Get a document by ID."""
        return self.documents.get(doc_id)
    
    def get_all_documents(self) -> List[Dict]:
        """Get all documents as dictionaries."""
        return [doc.to_dict() for doc in self.documents.values()]
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document."""
        if doc_id in self.documents:
            doc = self.documents[doc_id]
            
            # Remove file
            file_ext = doc.file_type
            stored_filename = f"{doc_id}{file_ext}"
            file_path = self.documents_dir / stored_filename
            if file_path.exists():
                file_path.unlink()
            
            # Remove from index
            del self.documents[doc_id]
            self._save_index()
            return True
        return False
    
    def clear_all_documents(self):
        """Delete all documents."""
        for doc in list(self.documents.values()):
            file_ext = doc.file_type
            stored_filename = f"{doc.doc_id}{file_ext}"
            file_path = self.documents_dir / stored_filename
            if file_path.exists():
                file_path.unlink()
        
        self.documents.clear()
        self._save_index()


# Singleton instance
_rag_engine: Optional[SimpleRAGEngine] = None


def get_rag_engine() -> SimpleRAGEngine:
    """Get or create the RAG engine singleton."""
    global _rag_engine
    
    if _rag_engine is None:
        from flask import current_app
        documents_dir = current_app.config.get('DOCUMENTS_DIR', 'data/documents')
        _rag_engine = SimpleRAGEngine(documents_dir)
    
    return _rag_engine