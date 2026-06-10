from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
import os

db = SQLAlchemy()
migrate = Migrate()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    basedir = os.path.abspath(os.path.dirname(__file__))
    
    # Database selection logic
    database_url = os.environ.get('DATABASE_URL')
    if database_url:
        # Fix Vercel/Heroku style URLs (postgres -> postgresql)
        if database_url.startswith("postgres://"):
            database_url = database_url.replace("postgres://", "postgresql://", 1)
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    else:
        # Fallback to local SQLite
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, '..', 'splitmate.db')
        
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-for-splitmate')

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Setup logging and error handlers
    from app.errors import setup_logging, register_error_handlers
    setup_logging(app)
    register_error_handlers(app)

    @app.template_filter('datetime_format')
    def datetime_format(value):
        from datetime import datetime
        if not value: return ""
        if isinstance(value, str):
            try:
                value = datetime.fromisoformat(value)
            except:
                return value
        return value.strftime('%b %d, %H:%M')

    @app.template_filter('money_format')
    def money_format(value):
        """Format cents into a decimal string with 2 decimal places."""
        if value is None: return "0.00"
        return "{:,.2f}".format(float(value) / 100.0)

    # Register blueprints
    from app.api.groups import groups_bp
    from app.api.expenses import expenses_bp
    from app.api.settlements import settlements_bp
    from app.api.users import users_bp
    from app.api.auth import auth_bp
    from app.views import views_bp
    
    app.register_blueprint(views_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(groups_bp, url_prefix='/api/groups')
    app.register_blueprint(expenses_bp, url_prefix='/api/expenses')
    app.register_blueprint(settlements_bp, url_prefix='/api/settlements')
    app.register_blueprint(users_bp, url_prefix='/api/users')

    # Create tables
    with app.app_context():
        # Ensure all models are imported before calling create_all
        from app.models import core, expense, invitation, settlement, activity, recurring
        db.create_all()

    return app
