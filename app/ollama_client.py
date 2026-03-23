"""
Ollama client for interacting with local LLM models.
Provides streaming chat and embedding capabilities.
"""

import requests
import json
from typing import Generator, Optional, Dict, Any, List


class OllamaClient:
    """Client for interacting with Ollama local LLM server."""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2:7b"):
        """Initialize the Ollama client.
        
        Args:
            base_url: Base URL of the Ollama server
            model: Default model to use
        """
        self.base_url = base_url.rstrip('/')
        self.model = model
        self._check_connection()
    
    def _check_connection(self) -> bool:
        """Check if Ollama server is running and accessible."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def is_ready(self) -> bool:
        """Check if the client is ready to use."""
        return self._check_connection()
    
    def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available models."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                return response.json().get('models', [])
            return []
        except Exception:
            return []
    
    def chat(self, 
             messages: List[Dict[str, str]], 
             model: Optional[str] = None,
             temperature: float = 0.7,
             stream: bool = True) -> Generator[str, None]:
        """Send a chat request to the LLM.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Override default model
            temperature: Sampling temperature (0-1)
            stream: Whether to stream the response
            
        Yields:
            Chunks of the response text
        """
        model = model or self.model
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": temperature
            }
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                stream=stream,
                timeout=120
            )
            
            if response.status_code != 200:
                yield f"Error: Received status code {response.status_code}"
                return
            
            if stream:
                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if 'message' in data and 'content' in data['message']:
                                yield data['message']['content']
                            elif 'done' in data and data['done']:
                                break
                        except json.JSONDecodeError:
                            continue
            else:
                data = response.json()
                if 'message' in data:
                    yield data['message'].get('content', '')
        except requests.exceptions.Timeout:
            yield "Error: Request timed out. The model might be loading. Please try again."
        except requests.exceptions.ConnectionError:
            yield "Error: Cannot connect to Ollama. Make sure Ollama is running (run 'ollama serve')."
        except Exception as e:
            yield f"Error: {str(e)}"
    
    def generate_embeddings(self, text: str) -> List[float]:
        """Generate embeddings for text using the embedding model.
        
        Args:
            text: Text to generate embeddings for
            
        Returns:
            List of embedding values
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model,
                    "prompt": text
                },
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json().get('embedding', [])
            return []
        except Exception:
            return []
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model."""
        try:
            response = requests.get(f"{self.base_url}/api/show", params={"name": self.model}, timeout=10)
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception:
            return {}


# Singleton instance
_client: Optional[OllamaClient] = None


def get_ollama_client(base_url: str = None, model: str = None) -> OllamaClient:
    """Get or create the Ollama client singleton.
    
    Args:
        base_url: Override default base URL
        model: Override default model
        
    Returns:
        OllamaClient instance
    """
    global _client
    
    if _client is None:
        from flask import current_app
        base_url = base_url or current_app.config.get('OLLAMA_BASE_URL', 'http://localhost:11434')
        model = model or current_app.config.get('OLLAMA_MODEL', 'llama3.2:7b')
        _client = OllamaClient(base_url=base_url, model=model)
    
    return _client


def reset_ollama_client():
    """Reset the client singleton (useful for testing)."""
    global _client
    _client = None