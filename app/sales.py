from flask import Blueprint, flash, render_template, request

from app.auth import login_required
from app.db import get_db

bp = Blueprint("sales", __name__)


@bp.route("/sales")
@login_required
def llistat():
    db = get_db()

    capacitat_min = request.args.get("capacitat_min", "").strip()
    capacitat_min_valor = None
    if capacitat_min:
        if not capacitat_min.isdigit() or int(capacitat_min) < 1:
            flash("Error: la capacitat mínima ha de ser un enter positiu")
        else:
            capacitat_min_valor = int(capacitat_min)

    equipaments_demanats = [
        e.strip() for e in request.args.getlist("equipament") if e.strip()
    ]

    files_sales = db.execute(
        "SELECT id, nom, capacitat FROM sala WHERE activa = 1 ORDER BY nom"
    ).fetchall()

    files_equipaments = db.execute(
        "SELECT se.sala_id, e.nom "
        "FROM sala_equipament se "
        "JOIN equipament e ON e.id = se.equipament_id "
        "JOIN sala s ON s.id = se.sala_id "
        "WHERE s.activa = 1 "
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
            "equipaments": equipaments_per_sala.get(fila["id"], []),
        }
        for fila in files_sales
    ]

    if capacitat_min_valor is not None:
        sales = [s for s in sales if s["capacitat"] >= capacitat_min_valor]

    if equipaments_demanats:
        sales = [
            s
            for s in sales
            if all(e in s["equipaments"] for e in equipaments_demanats)
        ]

    equipaments = [
        fila["nom"]
        for fila in db.execute(
            "SELECT nom FROM equipament ORDER BY nom"
        ).fetchall()
    ]

    return render_template(
        "sales/llistat.html",
        sales=sales,
        equipaments=equipaments,
        capacitat_min=capacitat_min,
        equipaments_demanats=equipaments_demanats,
    )
