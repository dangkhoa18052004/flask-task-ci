import pytest

from app.models import User
from app.services.user_service import login_user, register_user



def test_register_user_success(app):
    with app.app_context():
        user = register_user("alice", "123456")
        assert user.username == "alice"
        assert user.password_hash != "123456"



def test_register_user_duplicate(app):
    with app.app_context():
        register_user("alice", "123456")
        with pytest.raises(ValueError, match="Username already exists"):
            register_user("alice", "123456")



def test_register_user_requires_username(app):
    with app.app_context():
        with pytest.raises(ValueError, match="Username is required"):
            register_user("   ", "123456")



def test_register_user_requires_password_length(app):
    with app.app_context():
        with pytest.raises(ValueError, match="Password must be at least 6 characters"):
            register_user("alice", "123")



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



def test_password_is_hashed(app):
    with app.app_context():
        user = register_user("alice", "123456")
        loaded_user = User.query.filter_by(username="alice").first()
        assert loaded_user.password_hash != "123456"
        assert loaded_user.check_password("123456") is True
        assert loaded_user.id == user.id
