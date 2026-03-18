from flask import Flask

from app.config import DevelopmentConfig
from app.extensions import db


def create_app(config_object=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)

    from app.models import User, Task
    from app.routes.auth_routes import auth_bp
    from app.routes.task_routes import task_bp
    from app.routes.web_routes import web_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(web_bp)

    with app.app_context():
        db.create_all()

    return app