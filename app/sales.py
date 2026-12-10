from flask import Blueprint, render_template

from app.auth import login_required
from app.db import get_db

bp = Blueprint("sales", __name__)


@bp.route("/sales")
@login_required
def llistat():
    db = get_db()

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

    return render_template("sales/llistat.html", sales=sales)
