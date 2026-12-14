from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app.auth import admin_required, login_required
from app.db import get_db

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@login_required
@admin_required
def inici():
    return render_template("admin/inici.html")


def _validar_sala(db, nom, capacitat, sala_id=None):
    if not nom or not capacitat.isdigit() or int(capacitat) < 1:
        return "Error: el nom és obligatori i la capacitat ha de ser un enter positiu"
    consulta = "SELECT 1 FROM sala WHERE nom = ?"
    parametres = [nom]
    if sala_id is not None:
        consulta += " AND id != ?"
        parametres.append(sala_id)
    if db.execute(consulta, parametres).fetchone() is not None:
        return "Error: ja existeix una sala amb aquest nom"
    return None


def _guardar_equipaments(db, sala_id, equipaments_triats):
    db.execute("DELETE FROM sala_equipament WHERE sala_id = ?", (sala_id,))
    for nom_equipament in dict.fromkeys(equipaments_triats):
        fila = db.execute(
            "SELECT id FROM equipament WHERE nom = ?", (nom_equipament,)
        ).fetchone()
        if fila is not None:
            db.execute(
                "INSERT OR IGNORE INTO sala_equipament (sala_id, equipament_id) "
                "VALUES (?, ?)",
                (sala_id, fila["id"]),
            )


@bp.route("/sales", methods=("GET", "POST"))
@login_required
@admin_required
def sales():
    db = get_db()

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        capacitat = request.form.get("capacitat", "").strip()
        equipaments_triats = request.form.getlist("equipament")

        error = _validar_sala(db, nom, capacitat)

        if error is None:
            cursor = db.execute(
                "INSERT INTO sala (nom, capacitat, activa) VALUES (?, ?, 1)",
                (nom, int(capacitat)),
            )
            sala_id = cursor.lastrowid
            _guardar_equipaments(db, sala_id, equipaments_triats)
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


@bp.route("/sales/<int:sala_id>/editar", methods=("GET", "POST"))
@login_required
@admin_required
def editar_sala(sala_id):
    db = get_db()
    fila_sala = db.execute(
        "SELECT id, nom, capacitat, activa FROM sala WHERE id = ?",
        (sala_id,),
    ).fetchone()
    if fila_sala is None:
        abort(404)

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        capacitat = request.form.get("capacitat", "").strip()
        equipaments_triats = request.form.getlist("equipament")
        error = _validar_sala(db, nom, capacitat, sala_id=sala_id)
        if error is None:
            db.execute(
                "UPDATE sala SET nom = ?, capacitat = ? WHERE id = ?",
                (nom, int(capacitat), sala_id),
            )
            _guardar_equipaments(db, sala_id, equipaments_triats)
            db.commit()
            flash("Sala actualitzada correctament")
            return redirect(url_for("admin.sales"))
        flash(error)
        sala = {
            "id": sala_id,
            "nom": nom,
            "capacitat": capacitat,
            "equipaments": equipaments_triats,
        }
    else:
        equipaments = [
            fila["nom"]
            for fila in db.execute(
                "SELECT e.nom FROM sala_equipament se "
                "JOIN equipament e ON e.id = se.equipament_id "
                "WHERE se.sala_id = ? ORDER BY e.nom",
                (sala_id,),
            ).fetchall()
        ]
        sala = {
            "id": fila_sala["id"],
            "nom": fila_sala["nom"],
            "capacitat": fila_sala["capacitat"],
            "equipaments": equipaments,
        }

    equipaments = [
        fila["nom"]
        for fila in db.execute("SELECT nom FROM equipament ORDER BY nom")
    ]
    return render_template(
        "admin/editar_sala.html", sala=sala, equipaments=equipaments
    )


@bp.route("/sales/<int:sala_id>/estat", methods=("POST",))
@login_required
@admin_required
def estat_sala(sala_id):
    db = get_db()
    sala = db.execute(
        "SELECT id, activa FROM sala WHERE id = ?", (sala_id,)
    ).fetchone()
    if sala is None:
        abort(404)
    nou_estat = 0 if sala["activa"] else 1
    db.execute("UPDATE sala SET activa = ? WHERE id = ?", (nou_estat, sala_id))
    db.commit()
    flash("Estat de la sala actualitzat")
    return redirect(url_for("admin.sales"))


@bp.route("/estadistiques")
@login_required
@admin_required
def estadistiques():
    db = get_db()
    ocupacio = db.execute(
        "SELECT s.nom AS sala_nom, "
        "COUNT(CASE WHEN r.estat != 'cancel·lada' THEN 1 END) AS total "
        "FROM sala s "
        "LEFT JOIN reserva r ON r.sala_id = s.id "
        "GROUP BY s.id, s.nom "
        "ORDER BY s.nom"
    ).fetchall()
    franges = db.execute(
        "SELECT hora_inici, COUNT(*) AS total "
        "FROM reserva "
        "WHERE estat != 'cancel·lada' "
        "GROUP BY hora_inici "
        "ORDER BY total DESC, hora_inici ASC"
    ).fetchall()
    return render_template(
        "admin/estadistiques.html", ocupacio=ocupacio, franges=franges
    )
