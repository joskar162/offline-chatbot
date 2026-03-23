"""
Configuration settings for the AcademicAssistant Offline application.
"""

import os
from pathlib import Path


class Config:
    """Application configuration."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'academic-assistant-offline')
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # Ollama settings
    OLLAMA_BASE_URL = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
    OLLAMA_MODEL = os.environ.get('OLLAMA_MODEL', 'llama3.2:7b')
    OLLAMA_EMBEDDING_MODEL = os.environ.get('OLLAMA_EMBEDDING_MODEL', 'nomic-embed-text')
    
    # Data directories
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / 'data'
    CONVERSATIONS_DIR = DATA_DIR / 'conversations'
    DOCUMENTS_DIR = DATA_DIR / 'documents'
    CHROMA_DIR = DATA_DIR / 'chroma'
    
    # Chat settings
    MAX_HISTORY_MESSAGES = 50
    STREAM_CHUNK_SIZE = 10
    
    # RAG settings
    RAG_ENABLED = True
    RAG_TOP_K = 5
    RAG_CHUNK_SIZE = 500
    RAG_CHUNK_OVERLAP = 50


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False


# Configuration mapping
config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config():
    """Get the appropriate configuration based on environment."""
    env = os.environ.get('FLASK_ENV', 'development')
    return config_by_name.get(env, DevelopmentConfig)