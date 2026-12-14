from werkzeug.security import generate_password_hash

from app.db import get_db


def _preparar_sales(app, sales):
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM sala_equipament")
        db.execute("DELETE FROM sala")
        for nom, capacitat, equipaments, activa in sales:
            cursor = db.execute(
                "INSERT INTO sala (nom, capacitat, activa) VALUES (?, ?, ?)",
                (nom, capacitat, activa),
            )
            sala_id = cursor.lastrowid
            for nom_equipament in equipaments:
                equipament_id = db.execute(
                    "SELECT id FROM equipament WHERE nom = ?", (nom_equipament,)
                ).fetchone()["id"]
                db.execute(
                    "INSERT INTO sala_equipament (sala_id, equipament_id) "
                    "VALUES (?, ?)",
                    (sala_id, equipament_id),
                )
        db.commit()


def _iniciar_sessio_anna(app, client):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO usuari (nom, email, contrasenya_hash, rol) "
            "VALUES (?, ?, ?, ?)",
            (
                "Anna",
                "anna@uab.cat",
                generate_password_hash("clau12345"),
                "estudiant",
            ),
        )
        db.commit()

    client.post(
        "/login",
        data={"email": "anna@uab.cat", "contrasenya": "clau12345"},
    )


def test_gs13_llistat_de_sales(app, client):
    _preparar_sales(
        app,
        [
            ("B201", 10, ["projector", "pissarra"], 1),
            ("A101", 4, ["pissarra", "endolls"], 1),
        ],
    )
    _iniciar_sessio_anna(app, client)

    resposta = client.get("/sales")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert html.index("A101") < html.index("B201")

    bloc_a101 = html[html.index("A101") : html.index("B201")]
    assert "4" in bloc_a101
    assert "pissarra" in bloc_a101
    assert "endolls" in bloc_a101

    bloc_b201 = html[html.index("B201") :]
    assert "10" in bloc_b201
    assert "projector" in bloc_b201
    assert "pissarra" in bloc_b201


def test_gs14_sala_inactiva_no_apareix(app, client):
    _preparar_sales(
        app,
        [
            ("A101", 4, ["pissarra"], 1),
            ("A102", 6, ["projector"], 0),
        ],
    )
    _iniciar_sessio_anna(app, client)

    html = client.get("/sales").get_data(as_text=True)

    assert "A101" in html
    assert "A102" not in html


def test_gs15_filtre_per_capacitat_minima(app, client):
    _preparar_sales(
        app,
        [
            ("A101", 4, ["pissarra"], 1),
            ("A102", 6, ["projector"], 1),
            ("B201", 10, ["pissarra"], 1),
        ],
    )
    _iniciar_sessio_anna(app, client)

    html = client.get("/sales?capacitat_min=6").get_data(as_text=True)

    assert "A102" in html
    assert "B201" in html
    assert "A101" not in html


def test_gs16_filtre_per_equipament(app, client):
    _preparar_sales(
        app,
        [
            ("A101", 4, ["pissarra", "endolls"], 1),
            ("A102", 6, ["projector"], 1),
            ("B201", 10, ["projector", "pissarra"], 1),
        ],
    )
    _iniciar_sessio_anna(app, client)

    html = client.get(
        "/sales?equipament=projector&equipament=pissarra"
    ).get_data(as_text=True)

    assert "B201" in html
    assert "A101" not in html
    assert "A102" not in html


def test_gs17_filtre_sense_resultats(app, client):
    _preparar_sales(
        app,
        [
            ("A101", 4, ["pissarra"], 1),
            ("B301", 12, ["projector"], 1),
        ],
    )
    _iniciar_sessio_anna(app, client)

    html = client.get("/sales?capacitat_min=50").get_data(as_text=True)

    assert "No s'han trobat sales amb els criteris indicats." in html


def test_gs18_capacitat_minima_no_valida(app, client):
    _preparar_sales(
        app,
        [
            ("A101", 4, ["pissarra"], 1),
            ("B201", 10, ["projector"], 1),
        ],
    )
    _iniciar_sessio_anna(app, client)

    html = client.get("/sales?capacitat_min=abc").get_data(as_text=True)

    assert "Error: la capacitat mínima ha de ser un enter positiu" in html
    assert "A101" in html
    assert "B201" in html


def test_gs19_capacitat_minima_negativa(app, client):
    _preparar_sales(
        app,
        [
            ("A101", 4, ["pissarra"], 1),
            ("B201", 10, ["projector"], 1),
        ],
    )
    _iniciar_sessio_anna(app, client)

    html = client.get("/sales?capacitat_min=-3").get_data(as_text=True)

    assert "Error: la capacitat mínima ha de ser un enter positiu" in html
