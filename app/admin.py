from flask import Blueprint, render_template

from app.auth import admin_required, login_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@login_required
@admin_required
def inici():
    return render_template("admin/inici.html")
