from pathlib import Path

from flask import Flask

from app import admin, auth, db, reserves, sales


def create_app(config=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY="unisales-dev",
        DATABASE=str(Path(app.root_path).parent / "data" / "unisales.db"),
    )

    if config:
        app.config.update(config)

    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(sales.bp)
    app.register_blueprint(reserves.bp)

    @app.context_processor
    def injectar_usuari_actual():
        return {"usuari_actual": auth.get_usuari_actual()}

    return app
