from datetime import datetime

from flask import Blueprint, current_app

bp = Blueprint("reserves", __name__)


def ara():
    return current_app.config.get("ARA") or datetime.now()
