import logging
from flask import jsonify

def setup_logging(app):
    """Configure basic logging for the application."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    app.logger.info("Logging initialized")

def register_error_handlers(app):
    """Register global error handlers for the Flask app."""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Bad Request',
            'message': str(error.description) if hasattr(error, 'description') else str(error)
        }), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'Not Found',
            'message': 'The requested resource could not be found.'
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Server Error: {error}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unexpected error occurred on the server.'
        }), 500

    @app.errorhandler(Exception)
    def handle_exception(e):
        app.logger.exception(f"Unhandled Exception: {e}")
        return jsonify({
            'error': 'Internal Server Error',
            'message': 'An unhandled exception occurred.'
        }), 500
