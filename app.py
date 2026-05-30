import os

from flask import Flask

from config import config_by_name
from extensions import bcrypt, csrf, db, limiter, login_manager


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    config_class = config_by_name.get(config_name, config_by_name['default'])
    if config_name == 'production':
        config_class.validate()

    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    from routes.alerts import alerts as alerts_bp
    from routes.auth import auth as auth_bp
    from routes.dashboard import dashboard as dashboard_bp
    from routes.reports import reports as reports_bp
    from routes.sites import sites as sites_bp
    from models.alert import Alert  # noqa: F401
    from models.contractor import Contractor
    from models.reading import Reading  # noqa: F401
    from models.site import Site  # noqa: F401

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Contractor, int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(sites_bp)
    app.register_blueprint(alerts_bp)
    app.register_blueprint(reports_bp)

    with app.app_context():
        db.create_all()

    from services.scheduler import init_scheduler
    init_scheduler(app)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=app.config.get('DEBUG', False))
