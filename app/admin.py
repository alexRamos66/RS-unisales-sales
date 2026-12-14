from flask import Blueprint, flash, redirect, render_template, request, url_for

from app.auth import admin_required, login_required
from app.db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@login_required
@admin_required
def inici():
    return render_template("admin/inici.html")


@bp.route("/sales", methods=("GET", "POST"))
@login_required
@admin_required
def sales():
    db = get_db()

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        capacitat = request.form.get("capacitat", "").strip()
        equipaments_triats = request.form.getlist("equipament")

        error = None
        if not nom or not capacitat.isdigit() or int(capacitat) < 1:
            error = (
                "Error: el nom és obligatori i la capacitat ha de ser un "
                "enter positiu"
            )
        elif db.execute(
            "SELECT 1 FROM sala WHERE nom = ?", (nom,)
        ).fetchone() is not None:
            error = "Error: ja existeix una sala amb aquest nom"

        if error is None:
            cursor = db.execute(
                "INSERT INTO sala (nom, capacitat, activa) VALUES (?, ?, 1)",
                (nom, int(capacitat)),
            )
            sala_id = cursor.lastrowid
            for nom_equipament in dict.fromkeys(equipaments_triats):
                fila = db.execute(
                    "SELECT id FROM equipament WHERE nom = ?",
                    (nom_equipament,),
                ).fetchone()
                if fila is not None:
                    db.execute(
                        "INSERT OR IGNORE INTO sala_equipament "
                        "(sala_id, equipament_id) VALUES (?, ?)",
                        (sala_id, fila["id"]),
                    )
            db.commit()
            flash("Sala creada correctament")
            return redirect(url_for("admin.sales"))

        flash(error)

    files_sales = db.execute(
        "SELECT id, nom, capacitat, activa FROM sala ORDER BY nom"
    ).fetchall()

    files_equipaments = db.execute(
        "SELECT se.sala_id, e.nom "
        "FROM sala_equipament se "
        "JOIN equipament e ON e.id = se.equipament_id "
        "ORDER BY e.nom"
    ).fetchall()

    equipaments_per_sala = {}
    for fila in files_equipaments:
        equipaments_per_sala.setdefault(fila["sala_id"], []).append(fila["nom"])

    sales = [
        {
            "id": fila["id"],
            "nom": fila["nom"],
            "capacitat": fila["capacitat"],
            "activa": bool(fila["activa"]),
            "equipaments": equipaments_per_sala.get(fila["id"], []),
        }
        for fila in files_sales
    ]

    equipaments = [
        fila["nom"]
        for fila in db.execute("SELECT nom FROM equipament ORDER BY nom")
    ]

    return render_template(
        "admin/sales.html", sales=sales, equipaments=equipaments
    )
