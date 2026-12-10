from pathlib import Path

from app.db import get_db


def test_gs01_creacio_base_de_dades(app):
    ruta = Path(app.config["DATABASE"])
    assert ruta.exists()

    with app.app_context():
        taules = {
            fila["name"]
            for fila in get_db().execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert {"usuari", "sala", "equipament", "sala_equipament", "reserva"} <= taules


def test_gs02_dades_inicials(app):
    with app.app_context():
        db = get_db()

        total_sales = db.execute("SELECT COUNT(*) FROM sala").fetchone()[0]
        assert total_sales == 6

        equipaments = {
            fila["nom"] for fila in db.execute("SELECT nom FROM equipament")
        }
        assert equipaments == {"pissarra", "projector", "endolls"}

        admin = db.execute(
            "SELECT rol FROM usuari WHERE email = ?", ("admin@unisales.cat",)
        ).fetchone()
        assert admin is not None
        assert admin["rol"] == "admin"
