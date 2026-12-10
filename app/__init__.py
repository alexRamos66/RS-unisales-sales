from flask import Flask


def create_app(config=None):
    app = Flask(__name__)

    app.config.from_mapping(
        SECRET_KEY="unisales-dev",
    )

    if config:
        app.config.update(config)

    return app
