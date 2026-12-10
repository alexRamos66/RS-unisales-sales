from werkzeug.security import generate_password_hash

from app.db import get_db


def _crear_usuari(app, nom, email, contrasenya, rol="estudiant"):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO usuari (nom, email, contrasenya_hash, rol) "
            "VALUES (?, ?, ?, ?)",
            (nom, email, generate_password_hash(contrasenya), rol),
        )
        db.commit()


def test_gs03_registre_correcte(app, client):
    resposta = client.post(
        "/registre",
        data={"nom": "Anna", "email": "anna@uab.cat", "contrasenya": "clau12345"},
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/login")

    with client.session_transaction() as sessio:
        missatges = [text for _, text in sessio.get("_flashes", [])]
    assert "Compte creat correctament" in missatges

    with app.app_context():
        usuari = get_db().execute(
            "SELECT * FROM usuari WHERE email = ?", ("anna@uab.cat",)
        ).fetchone()

    assert usuari is not None
    assert usuari["rol"] == "estudiant"
    assert usuari["contrasenya_hash"] != "clau12345"


def test_gs04_registre_amb_camps_buits(app, client):
    resposta = client.post(
        "/registre",
        data={"nom": "", "email": "anna@uab.cat", "contrasenya": "clau12345"},
    )

    assert "Error: tots els camps són obligatoris" in resposta.get_data(as_text=True)

    with app.app_context():
        total = get_db().execute("SELECT COUNT(*) FROM usuari").fetchone()[0]

    assert total == 1


def test_gs05_registre_amb_correu_repetit(app, client):
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")

    resposta = client.post(
        "/registre",
        data={"nom": "Anna 2", "email": "anna@uab.cat", "contrasenya": "clau12345"},
    )

    assert "Error: aquest correu ja està registrat" in resposta.get_data(as_text=True)

    with app.app_context():
        total = get_db().execute(
            "SELECT COUNT(*) FROM usuari WHERE email = ?", ("anna@uab.cat",)
        ).fetchone()[0]

    assert total == 1


def test_gs06_registre_amb_contrasenya_curta(app, client):
    resposta = client.post(
        "/registre",
        data={"nom": "Pau", "email": "pau@uab.cat", "contrasenya": "abc123"},
    )

    assert (
        "Error: la contrasenya ha de tenir almenys 8 caràcters"
        in resposta.get_data(as_text=True)
    )

    with app.app_context():
        usuari = get_db().execute(
            "SELECT 1 FROM usuari WHERE email = ?", ("pau@uab.cat",)
        ).fetchone()

    assert usuari is None


def test_gs07_inici_de_sessio_correcte(app, client):
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")

    resposta = client.post(
        "/login",
        data={"email": "anna@uab.cat", "contrasenya": "clau12345"},
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/sales")

    with client.session_transaction() as sessio:
        assert "usuari_id" in sessio


def test_gs08_inici_de_sessio_amb_dades_incorrectes(app, client):
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")

    resposta = client.post(
        "/login",
        data={"email": "anna@uab.cat", "contrasenya": "altra12345"},
    )

    assert "Error: correu o contrasenya incorrectes" in resposta.get_data(
        as_text=True
    )

    with client.session_transaction() as sessio:
        assert "usuari_id" not in sessio


def test_gs09_tancar_sessio(app, client):
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    client.post(
        "/login",
        data={"email": "anna@uab.cat", "contrasenya": "clau12345"},
    )

    resposta = client.get("/logout")

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/login")

    with client.session_transaction() as sessio:
        missatges = [text for _, text in sessio.get("_flashes", [])]
        assert "Sessió tancada" in missatges
        assert "usuari_id" not in sessio
