"""
=============================================================================
Campus Thrift Marketplace - Main Flask Application Entry Point
Registers modular blueprints, serves frontend static assets,
and configures session security, CORS headers, and error handlers.
=============================================================================
"""

import os
import sys
from pathlib import Path

# Ensure project root is in sys.path so 'backend.*' imports resolve cleanly
base_dir = Path(__file__).resolve().parent
project_root = base_dir.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from flask import Flask, jsonify, request, send_from_directory
from dotenv import load_dotenv

# Load environment variables
frontend_dir = base_dir.parent / 'frontend'
load_dotenv(base_dir / '.env', override=True)
load_dotenv(base_dir.parent / '.env', override=True)

def create_app():
    """Application factory creating the configured Flask app instance."""
    app = Flask(__name__, static_folder=str(frontend_dir), static_url_path='')

    # Security and session configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'campus_thrift_dev_secret_key_change_in_production_2026')
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['JSON_SORT_KEYS'] = False

    # Enable CORS for flexible local preview & testing
    @app.after_request
    def apply_cors_headers(response):
        origin = request.headers.get('Origin')
        if origin:
            response.headers['Access-Control-Allow-Origin'] = origin
            response.headers['Access-Control-Allow-Credentials'] = 'true'
            response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
            response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, X-Requested-With'
        return response

    # Preflight OPTIONS handler
    @app.route('/api/<path:path>', methods=['OPTIONS'])
    def options_handler(path):
        return ('', 204)

    # Register modular feature blueprints
    from backend.routes.auth_routes import auth_bp
    from backend.routes.profile_routes import profile_bp
    from backend.routes.product_routes import product_bp
    from backend.routes.cart_routes import cart_bp
    from backend.routes.order_routes import order_bp
    from backend.routes.chat_routes import chat_bp
    from backend.routes.negotiation_routes import negotiation_bp
    from backend.routes.contact_routes import contact_bp
    from backend.routes.wishlist_routes import wishlist_bp
    from backend.routes.pickup_routes import pickup_bp
    from backend.routes.review_routes import review_bp
    from backend.routes.notification_routes import notification_bp
    from backend.routes.admin_routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(negotiation_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(wishlist_bp)
    app.register_blueprint(pickup_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(admin_bp)

    # Configure dedicated upload directory for product photos
    upload_folder = base_dir / 'uploads' / 'products'
    upload_folder.mkdir(parents=True, exist_ok=True)
    app.config['UPLOAD_FOLDER'] = str(upload_folder)
    app.config['MAX_CONTENT_LENGTH'] = 30 * 1024 * 1024  # 30 MB max request size

    @app.route('/uploads/products/<path:filename>')
    def serve_uploaded_product_image(filename):
        """Safely serves uploaded product images with traversal protection."""
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # Serve Frontend Pages & Assets directly from Flask
    @app.route('/')
    def serve_homepage():
        return send_from_directory(app.static_folder, 'index.html')

    @app.route('/<path:filename>')
    def serve_frontend_files(filename):
        target_path = Path(app.static_folder) / filename
        if target_path.is_file():
            return send_from_directory(app.static_folder, filename)
        elif (Path(app.static_folder) / f"{filename}.html").is_file():
            return send_from_directory(app.static_folder, f"{filename}.html")
        return jsonify({"success": False, "error": "File or endpoint not found."}), 404

    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint to verify backend operational state."""
        return jsonify({
            "status": "online",
            "project": "Campus Thrift Marketplace",
            "version": "1.0.0",
            "database": "MySQL 8.0"
        }), 200

    @app.errorhandler(404)
    def not_found_handler(e):
        return jsonify({"success": False, "error": "Resource not found."}), 404

    @app.errorhandler(500)
    def internal_error_handler(e):
        return jsonify({"success": False, "error": "Internal server error."}), 500

    return app

app = create_app()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    print(f"============================================================")
    print(f"🎓 Campus Thrift Marketplace Server Running!")
    print(f"👉 Local Web Access: http://127.0.0.1:{port}")
    print(f"👉 Backend REST API: http://127.0.0.1:{port}/api")
    print(f"============================================================")
    app.run(host='127.0.0.1', port=port, debug=True)
