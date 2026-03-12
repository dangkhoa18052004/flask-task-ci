import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from sqlalchemy import text

from app import create_app
from app.config import TestingConfig
from app.extensions import db as _db
from app.models import User


@pytest.fixture
def app():
    app = create_app(TestingConfig)

    with app.app_context():
        _db.drop_all()
        _db.create_all()

        # seed user mặc định cho CURRENT_USER_ID = 1
        default_user = User(id=1, username="testuser", password="123456")
        _db.session.add(default_user)
        _db.session.commit()

        # đồng bộ lại sequence của PostgreSQL sau khi chèn tay id=1
        _db.session.execute(
            text("SELECT setval(pg_get_serial_sequence('users', 'id'), COALESCE(MAX(id), 1)) FROM users;")
        )
        _db.session.commit()

        yield app

        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db(app):
    return _db