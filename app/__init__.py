from pathlib import Path

from flask import Flask

from app import db


def create_app(config=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY="unisales-dev",
        DATABASE=str(Path(app.root_path).parent / "data" / "unisales.db"),
    )

    if config:
        app.config.update(config)

    db.init_app(app)

    return app
