import pytest
from services.auth_service import register_user, authenticate_user


def test_registration_success(test_db_path):
    """Test successful user registration."""
    success, msg, user = register_user(
        full_name="Alice Smith",
        username="alice_s",
        email="alice@example.com",
        password="ValidPass123!",
        confirm_password="ValidPass123!",
        db_path=test_db_path
    )
    assert success is True
    assert user['username'] == 'alice_s'
    assert user['email'] == 'alice@example.com'


def test_duplicate_username_rejection(test_db_path, registered_user):
    """Test registration failure on duplicate username."""
    success, msg, user = register_user(
        full_name="Duplicate User",
        username="test_user",
        email="other@example.com",
        password="ValidPass123!",
        confirm_password="ValidPass123!",
        db_path=test_db_path
    )
    assert success is False
    assert "already registered" in msg


def test_weak_password_rejection(test_db_path):
    """Test rejection of weak password missing special character or uppercase."""
    success, msg, user = register_user(
        full_name="Weak User",
        username="weak_user",
        email="weak@example.com",
        password="password",
        confirm_password="password",
        db_path=test_db_path
    )
    assert success is False
    assert "Password must" in msg


def test_login_success_and_invalid(test_db_path, registered_user):
    """Test user authentication with valid and invalid credentials."""
    # Valid login
    success, msg, user = authenticate_user("test_user", "Password123!", db_path=test_db_path)
    assert success is True
    assert user['id'] == registered_user['id']

    # Invalid password
    success, msg, user = authenticate_user("test_user", "WrongPassword", db_path=test_db_path)
    assert success is False
    assert user is None


def test_protected_route_redirect(app_client):
    """Test that unauthenticated requests to dashboard redirect to login."""
    response = app_client.get('/dashboard', follow_redirects=False)
    assert response.status_code == 302
    assert '/login' in response.location
