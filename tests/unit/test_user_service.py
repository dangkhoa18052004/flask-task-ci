import pytest
from app.services.user_service import register_user, login_user

def test_register_user_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        assert user.username == "alice"

def test_register_user_duplicate(app):
    with app.app_context():
        register_user("alice", "123456")
        with pytest.raises(ValueError, match="Username already exists"):
            register_user("alice", "123456")

def test_login_user_success(app):
    with app.app_context():
        register_user("alice", "123456")
        user = login_user("alice", "123456")
        assert user.username == "alice"

def test_login_user_not_found(app):
    with app.app_context():
        with pytest.raises(ValueError, match="User not found"):
            login_user("ghost", "123456")

def test_login_user_wrong_password(app):
    with app.app_context():
        register_user("alice", "123456")
        with pytest.raises(ValueError, match="Wrong password"):
            login_user("alice", "000000")