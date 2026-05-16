"""
====================================================
WIZARD E-Commerce - Main Flask Application
Project: Wizard – AI Powered E-Commerce Platform
====================================================
"""

import os
import sys
from datetime import timedelta
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from flask_session import Session
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# ========================
# App Configuration
# ========================
app.secret_key = os.getenv('SECRET_KEY', 'wizard_secret_2024')
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = True
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)
app.config['SESSION_FILE_DIR'] = os.path.join(os.path.dirname(__file__), 'flask_session')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

# Create session directory
os.makedirs(app.config['SESSION_FILE_DIR'], exist_ok=True)

# Initialize extensions
Session(app)
CORS(app, 
     origins=['http://localhost:3000', 'http://localhost:5000', 'http://127.0.0.1:5500',
               'http://localhost:5500', 'null'],
     supports_credentials=True,
     allow_headers=['Content-Type', 'Authorization'],
     methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])

# ========================
# Register Blueprints
# ========================
from routes.auth_routes import auth_bp
from routes.product_routes import products_bp
from routes.cart_routes import cart_bp
from routes.order_routes import orders_bp
from routes.chatbot_routes import chatbot_bp, support_bp
from admin.admin_routes import admin_bp

app.register_blueprint(auth_bp)
app.register_blueprint(products_bp)
app.register_blueprint(cart_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(chatbot_bp)
app.register_blueprint(support_bp)
app.register_blueprint(admin_bp)

# ========================
# Static Frontend Serving
# ========================
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'Frontend')


@app.route('/')
def index():
    """Serve the main frontend page."""
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.route('/<path:filename>')
def serve_frontend(filename):
    """Serve any frontend file."""
    # Try to serve from frontend directory
    frontend_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.exists(frontend_path):
        return send_from_directory(FRONTEND_DIR, filename)
    return jsonify({'error': 'Not found'}), 404


# ========================
# API Health Check
# ========================
@app.route('/api/health', methods=['GET'])
def health_check():
    """API health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'app': 'Wizard E-Commerce',
        'version': '1.0.0'
    })


# ========================
# Error Handlers
# ========================
@app.errorhandler(404)
def not_found(e):
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'message': 'API endpoint not found'}), 404
    return send_from_directory(FRONTEND_DIR, 'index.html')


@app.errorhandler(500)
def internal_error(e):
    return jsonify({'success': False, 'message': 'Internal server error. Please try again.'}), 500


@app.errorhandler(413)
def too_large(e):
    return jsonify({'success': False, 'message': 'File too large. Max 16MB allowed.'}), 413


# ========================
# CORS Preflight Handler
# ========================
@app.before_request
def handle_preflight():
    if request.method == 'OPTIONS':
        from flask import Response
        response = Response()
        response.headers['Access-Control-Allow-Origin'] = request.headers.get('Origin', '*')
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        response.headers['Access-Control-Allow-Credentials'] = 'true'
        return response


# ========================
# Database Initialization
# ========================
def initialize_database():
    """Try to initialize database on startup."""
    try:
        from database.db import init_db
        init_db()
    except Exception as e:
        print(f"⚠️  Database init skipped: {e}")
        print("   The app will work without database (limited features)")


# ========================
# Run Application
# ========================
if __name__ == '__main__':
    print("=" * 60)
    print("  🧙 WIZARD E-Commerce Platform")
    print("=" * 60)
    
    # Try to initialize database
    initialize_database()
    
    print("\n🚀 Starting Flask server...")
    print(f"📍 URL: http://localhost:5000")
    print(f"🔧 Admin: http://localhost:5000/api/admin/dashboard")
    print(f"💬 Chat API: http://localhost:5000/api/chatbot/chat")
    print("=" * 60)
    
    app.run(
        debug=os.getenv('FLASK_DEBUG', 'True').lower() == 'true',
        host='0.0.0.0',
        port=5000
    )
