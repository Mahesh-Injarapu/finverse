import os
import pytest
from pathlib import Path
from app import create_app
from config import TestingConfig
from database.database import init_db, execute_query


@pytest.fixture(scope='function')
def test_db_path(tmp_path):
    """Fixture providing isolated temporary database path per test."""
    db_file = tmp_path / "test_finance.db"
    init_db(db_path=db_file)
    yield db_file
    # Cleanup file
    if db_file.exists():
        try:
            os.remove(db_file)
        except OSError:
            pass


@pytest.fixture(scope='function')
def app_client(test_db_path):
    """Fixture providing Flask test client configured with isolated test database."""
    class CustomTestConfig(TestingConfig):
        DATABASE_PATH = test_db_path
        TESTING = True
        WTF_CSRF_ENABLED = False

    app = create_app(config_class=CustomTestConfig)
    with app.test_client() as client:
        with app.app_context():
            yield client


@pytest.fixture(scope='function')
def registered_user(test_db_path):
    """Fixture creating a pre-registered test user."""
    from services.auth_service import register_user
    success, msg, user = register_user(
        full_name="Test User",
        username="test_user",
        email="test@example.com",
        password="Password123!",
        confirm_password="Password123!",
        db_path=test_db_path
    )
    return user
