from werkzeug.security import generate_password_hash

from app.db import get_db


def _crear_estudiant(app, nom, email, contrasenya):
    with app.app_context():
        db = get_db()
        db.execute(
            "INSERT INTO usuari (nom, email, contrasenya_hash, rol) "
            "VALUES (?, ?, ?, ?)",
            (nom, email, generate_password_hash(contrasenya), "estudiant"),
        )
        db.commit()


def test_gs10_pagina_protegida_sense_sessio(client):
    resposta = client.get("/sales")

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/login")


def test_gs11_estudiant_al_panell_d_administracio(app, client):
    _crear_estudiant(app, "Anna", "anna@uab.cat", "clau12345")
    client.post(
        "/login",
        data={"email": "anna@uab.cat", "contrasenya": "clau12345"},
    )

    resposta = client.get("/admin/")

    assert resposta.status_code == 403
    assert "Accés no permès" in resposta.get_data(as_text=True)


def test_gs12_administrador_al_panell_d_administracio(client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    resposta = client.get("/admin/")

    assert resposta.status_code == 200
