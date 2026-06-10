import pytest
from app import create_app, db
from app.models.core import User

@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })

    # The create_app already calls db.create_all(), 
    # but since we changed the URI to :memory:, we should ensure it's fresh.
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_homepage_loads(client):
    response = client.get('/')
    assert response.status_code == 200
    
    # Verify that the dev user was created automatically by the view logic
    with client.application.app_context():
        user = User.query.filter_by(email="dev@example.com").first()
        assert user is not None
        assert user.name == "Dev User"
