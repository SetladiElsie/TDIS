import os
from datetime import datetime
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

from config import config
from models import db, User
from routes import api
from auth_routes import auth_bp
from auth import init_auth, hash_password
from logger import setup_logging, get_logger
from errors import TenderAPIError
from cache import CacheManager
from email_service import init_email_service
from flask_migrate import Migrate

# Load environment variables
load_dotenv()

logger = get_logger(__name__)


def create_app(config_name=None):
    """Application factory"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize logging first
    setup_logging(app)
    logger.info(f"Flask app created in {config_name} mode")
    
    # Initialize database
    db.init_app(app)
    Migrate(app, db)
    
    # Initialize authentication
    init_auth(app)
    logger.info("Authentication system initialized")
    
    # Initialize cache
    try:
        cache_manager = CacheManager(app.config.get('REDIS_URL', 'redis://localhost:6379/0'))
        app.cache = cache_manager
        logger.info("Cache initialized")
    except Exception as e:
        logger.warning(f"Cache initialization failed: {str(e)}")
        logger.info("Using in-memory cache (Redis not available)")
        app.cache = None
    
    # Initialize email service
    try:
        email_service = init_email_service(app.config)
        app.email_service = email_service
        logger.info("Email service initialized")
    except Exception as e:
        logger.warning(f"Email service initialization failed: {str(e)}")
        app.email_service = None
    
    # Enable CORS with config
    cors_origins = app.config.get('CORS_ORIGINS', ['*'])
    logger.info(f"CORS origins configured: {cors_origins}")
    
    CORS(
        app,
        resources={r"/api/*": {
            "origins": cors_origins,
            "methods": app.config.get('CORS_METHODS', ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS']),
            "allow_headers": app.config.get('CORS_ALLOW_HEADERS', ['Content-Type', 'Authorization', 'Accept']),
            "supports_credentials": True,
            "max_age": 3600
        }}
    )
    logger.info("CORS enabled for all /api/* routes")
    
    # Register blueprints
    app.register_blueprint(api, url_prefix=app.config.get('API_PREFIX', '/api'))
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    logger.info("Blueprints registered: api, auth")
    
    def _is_postgres():
        return app.config['SQLALCHEMY_DATABASE_URI'].startswith('postgresql')

    # Create database tables (skipped when running Alembic migration commands)
    with app.app_context():
        try:
            _running_migration = os.getenv('FLASK_SKIP_DB_CREATE', 'false').lower() == 'true'
            if not _running_migration:
                db.create_all()
                logger.info("Database tables created/verified")

                # Seed default users only in development mode (controlled by environment variable)
                # For production, use the setup script or admin panel to create first admin
                seed_default_users = os.getenv('SEED_DEFAULT_USERS', 'false').lower() == 'true'
                
                if seed_default_users:
                    logger.info("Seeding default users (development mode)")
                    default_users = {
                        'Mukovhe':     ('mubva@tia-solutions.co.za', True),      # Admin
                        'Elsie':       ('elsie@tia-solutions.co.za', True),      # Admin
                        'Boitumelo':   ('boitumelo@tia-solutions.co.za', False),
                        'Dumisani':    ('dumisani@tia-solutions.co.za', False),
                        'Nhlanhla':    ('nhlanhla@tia-solutions.co.za', False),
                        'Keitumetse':  ('keitumetse@tia-solutions.co.za', False),
                    }
                    default_password = 'TempPass123!'  # Temporary password
                    
                    for name, (email, is_admin) in default_users.items():
                        user = User.query.filter_by(email=email).first()
                        if user is None:
                            # Create new user with authentication fields
                            user = User(
                                name=name,
                                email=email,
                                password_hash=hash_password(default_password),
                                is_admin=is_admin,
                                is_active=True
                            )
                            db.session.add(user)
                            logger.info(f"Created user: {name} (admin={is_admin})")
                        else:
                            # Update existing user with authentication fields if missing
                            if not hasattr(user, 'password_hash') or not user.password_hash:
                                user.password_hash = hash_password(default_password)
                            if not hasattr(user, 'is_admin'):
                                user.is_admin = is_admin
                            if not hasattr(user, 'is_active'):
                                user.is_active = True
                    
                    db.session.commit()
                    logger.info("Default users seeded/updated with authentication")
                else:
                    # Check if any admin user exists, if not, log a warning
                    admin_count = User.query.filter_by(is_admin=True).count()
                    if admin_count == 0:
                        logger.warning("=" * 80)
                        logger.warning("NO ADMIN USERS FOUND!")
                        logger.warning("Please create an admin user using: python create_admin.py")
                        logger.warning("=" * 80)

        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
    
    # Add security headers middleware
    @app.after_request
    def add_security_headers(response):
        """Add security headers to responses"""
        for header, value in app.config.get('SECURITY_HEADERS', {}).items():
            if value:
                response.headers[header] = value
        return response
    
    # Error handlers
    @app.errorhandler(400)
    def bad_request(error):
        logger.warning(f"Bad request: {str(error)}")
        return jsonify({
            'error': 'Bad request',
            'code': 'BAD_REQUEST',
            'message': str(error.description) if hasattr(error, 'description') else 'Invalid request'
        }), 400
    
    @app.errorhandler(404)
    def not_found(error):
        logger.warning(f"Not found: {request.path}")
        return jsonify({
            'error': 'Not found',
            'code': 'NOT_FOUND',
            'message': f'Endpoint {request.path} not found'
        }), 404
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        logger.warning(f"Method not allowed: {request.method} {request.path}")
        return jsonify({
            'error': 'Method not allowed',
            'code': 'METHOD_NOT_ALLOWED',
            'message': f'{request.method} not allowed on {request.path}'
        }), 405
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        logger.warning(f"File too large: {request.remote_addr}")
        return jsonify({
            'error': 'File too large',
            'code': 'FILE_TOO_LARGE',
            'message': f'File exceeds maximum size of {app.config.get("MAX_CONTENT_LENGTH", 50*1024*1024) / (1024*1024):.0f}MB',
            'max_size': app.config.get('MAX_CONTENT_LENGTH')
        }), 413
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {str(error)}", exc_info=True)
        return jsonify({
            'error': 'Internal server error',
            'code': 'INTERNAL_ERROR',
            'message': 'An unexpected error occurred'
        }), 500
    
    @app.errorhandler(TenderAPIError)
    def handle_tender_api_error(error):
        """Handle custom TenderAPI errors"""
        logger.warning(f"API Error ({error.code}): {error.message}")
        response = error.to_dict()
        return jsonify(response), error.status_code
    
    # Root endpoint
    @app.route('/', methods=['GET'])
    def index():
        """API information endpoint"""
        return jsonify({
            'name': app.config.get('API_TITLE', 'Tender Document Extraction API'),
            'version': app.config.get('API_VERSION', '1.0.0'),
            'status': 'running',
            'endpoints': {
                'upload': 'POST /api/upload',
                'extract': 'POST /api/extract',
                'get_result': 'GET /api/results/<extraction_id>',
                'list_results': 'GET /api/results',
                'export': 'GET /api/export/<extraction_id>',
                'delete': 'DELETE /api/results/<extraction_id>',
                'health': 'GET /api/health',
                'docs': 'GET /api/docs',
            },
            'features': {
                'async_processing': app.config.get('ENABLE_ASYNC', False),
                'ocr_support': app.config.get('ENABLE_OCR', False),
                'ml_extraction': app.config.get('ENABLE_ML', False),
            }
        }), 200
    
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        try:
            from sqlalchemy import text
            db.session.execute(text('SELECT 1'))
            db_status = 'connected'
        except Exception as e:
            logger.warning(f"Database health check failed: {str(e)}")
            db_status = 'disconnected'

        cache_status = 'connected' if app.cache else 'unavailable'
        status = 'healthy' if db_status == 'connected' else 'degraded'

        return jsonify({
            'status': status,
            'timestamp': datetime.utcnow().isoformat(),
            'database': db_status,
            'cache': cache_status,
            'version': app.config.get('API_VERSION')
        }), 200
    
    @app.route('/api/docs', methods=['GET'])
    def api_documentation():
        """API documentation endpoint"""
        return jsonify({
            'title': app.config.get('API_TITLE'),
            'version': app.config.get('API_VERSION'),
            'description': 'Tender Document Extraction API',
            'base_url': request.base_url.rstrip('/'),
            'endpoints': {
                'POST /api/upload': {
                    'description': 'Upload a tender document',
                    'required_params': ['file'],
                    'returns': 'upload_id'
                },
                'POST /api/extract': {
                    'description': 'Extract information from uploaded document',
                    'required_params': ['upload_id'],
                    'returns': 'extraction_id'
                },
                'GET /api/results/<extraction_id>': {
                    'description': 'Get extraction results',
                    'returns': 'extracted_data'
                },
                'GET /api/results': {
                    'description': 'List all results',
                    'optional_params': ['page', 'limit', 'search', 'status'],
                    'returns': 'paginated_results'
                },
                'GET /api/export/<extraction_id>': {
                    'description': 'Export results',
                    'optional_params': ['format'],
                    'returns': 'json_or_csv'
                },
                'DELETE /api/results/<extraction_id>': {
                    'description': 'Delete extraction result',
                    'returns': 'success_message'
                }
            }
        }), 200
    
    # Request/response logging
    @app.before_request
    def log_request():
        """Log incoming request"""
        if not request.path.startswith('/static'):
            logger.debug(f"{request.method} {request.path} from {request.remote_addr}")

    @app.after_request
    def log_response(response):
        """Log response"""
        if not request.path.startswith('/static'):
            logger.debug(f"Response: {response.status_code} for {request.method} {request.path}")
        return response

    logger.info("Application initialized successfully")
    
    return app


# Create app instance for gunicorn (production)
app = create_app()


if __name__ == '__main__':
    # Only used for local development
    # Ensure upload and log directories exist
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)
    os.makedirs(app.config.get('LOGS_FOLDER', 'logs'), exist_ok=True)

    logger.info("Starting Flask development server")

    app.run(
        host=os.getenv('FLASK_HOST', '0.0.0.0'),
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=os.getenv('FLASK_ENV', 'development') == 'development'
    )