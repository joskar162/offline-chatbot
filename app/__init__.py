"""
AcademicAssistant Offline - Flask Application
A local AI chatbot for research and academic success.
"""

from flask import Flask
from flask_cors import CORS
import os
from pathlib import Path

# Get the base directory
BASE_DIR = Path(__file__).parent.parent


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__,
                template_folder=str(BASE_DIR / 'templates'),
                static_folder=str(BASE_DIR / 'static'))
    
    # Enable CORS for all routes
    CORS(app)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'academic-assistant-offline')
    app.config['OLLAMA_BASE_URL'] = os.environ.get('OLLAMA_BASE_URL', 'http://localhost:11434')
    app.config['DATA_DIR'] = str(BASE_DIR / 'data')
    app.config['CONVERSATIONS_DIR'] = str(BASE_DIR / 'data' / 'conversations')
    app.config['DOCUMENTS_DIR'] = str(BASE_DIR / 'data' / 'documents')
    
    # Ensure data directories exist
    os.makedirs(app.config['CONVERSATIONS_DIR'], exist_ok=True)
    os.makedirs(app.config['DOCUMENTS_DIR'], exist_ok=True)
    
    # Import and register blueprints
    from app.api import api_bp
    app.register_blueprint(api_bp, url_prefix='/api')
    
    @app.route('/')
    def index():
        """Render the main chat interface."""
        from flask import render_template
        return render_template('index.html')
    
    return app


# Create the app instance
app = create_app()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)