from flask import Blueprint, render_template

from app.auth import login_required

bp = Blueprint("sales", __name__)


@bp.route("/sales")
@login_required
def llistat():
    return render_template("sales/llistat.html")
