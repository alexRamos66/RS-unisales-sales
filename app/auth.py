from functools import wraps

from flask import (
    Blueprint,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import get_db

bp = Blueprint("auth", __name__)


def get_usuari_actual():
    usuari_id = session.get("usuari_id")
    if usuari_id is None:
        return None
    usuari = g.get("usuari")
    if usuari is None or usuari["id"] != usuari_id:
        usuari = get_db().execute(
            "SELECT * FROM usuari WHERE id = ?", (usuari_id,)
        ).fetchone()
        g.usuari = usuari
    return g.usuari


def login_required(vista):
    @wraps(vista)
    def embolcall(**kwargs):
        if "usuari_id" not in session:
            return redirect(url_for("auth.login"))
        return vista(**kwargs)

    return embolcall


def admin_required(vista):
    @wraps(vista)
    def embolcall(**kwargs):
        usuari = get_usuari_actual()
        if usuari is None:
            return redirect(url_for("auth.login"))
        if usuari["rol"] != "admin":
            return "Accés no permès", 403
        return vista(**kwargs)

    return embolcall


@bp.route("/registre", methods=("GET", "POST"))
def registre():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        email = request.form.get("email", "").strip()
        contrasenya = request.form.get("contrasenya", "")

        error = None
        if not nom or not email or not contrasenya:
            error = "Error: tots els camps són obligatoris"
        elif len(contrasenya) < 8:
            error = "Error: la contrasenya ha de tenir almenys 8 caràcters"

        db = get_db()
        if error is None:
            existeix = db.execute(
                "SELECT 1 FROM usuari WHERE email = ?", (email,)
            ).fetchone()
            if existeix is not None:
                error = "Error: aquest correu ja està registrat"

        if error is None:
            db.execute(
                "INSERT INTO usuari (nom, email, contrasenya_hash, rol) "
                "VALUES (?, ?, ?, ?)",
                (nom, email, generate_password_hash(contrasenya), "estudiant"),
            )
            db.commit()
            flash("Compte creat correctament")
            return redirect(url_for("auth.login"))

        flash(error)

    return render_template("auth/registre.html")


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        contrasenya = request.form.get("contrasenya", "")

        usuari = get_db().execute(
            "SELECT * FROM usuari WHERE email = ?", (email,)
        ).fetchone()

        if usuari is None or not check_password_hash(
            usuari["contrasenya_hash"], contrasenya
        ):
            flash("Error: correu o contrasenya incorrectes")
        else:
            session.clear()
            session["usuari_id"] = usuari["id"]
            return redirect("/sales")

    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("Sessió tancada")
    return redirect(url_for("auth.login"))
