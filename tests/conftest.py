import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.config import TestingConfig
from app.extensions import db as _db
from app.models import User
from app.utils.auth import generate_token


@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        _db.drop_all()
        _db.create_all()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def user_id(app):
    with app.app_context():
        user = User(username="alice")
        user.set_password("123456")
        _db.session.add(user)
        _db.session.commit()
        return user.id


@pytest.fixture
def second_user_id(app):
    with app.app_context():
        user = User(username="bob")
        user.set_password("123456")
        _db.session.add(user)
        _db.session.commit()
        return user.id


@pytest.fixture
def auth_headers(app, user_id):
    with app.app_context():
        return {"Authorization": f"Bearer {generate_token(user_id)}"}


@pytest.fixture
def second_auth_headers(app, second_user_id):
    with app.app_context():
        return {"Authorization": f"Bearer {generate_token(second_user_id)}"}