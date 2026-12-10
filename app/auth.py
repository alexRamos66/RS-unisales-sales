from flask import Blueprint, flash, redirect, render_template, request
from werkzeug.security import generate_password_hash

from app.db import get_db

bp = Blueprint("auth", __name__)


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
            return redirect("/login")

        flash(error)

    return render_template("auth/registre.html")
