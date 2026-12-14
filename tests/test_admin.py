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


def test_gs40_menu_de_navegacio_i_estils(app, client):
    _crear_estudiant(app, "Anna", "anna@uab.cat", "clau12345")

    resposta = client.get("/login")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert 'href="/static/style.css"' in html
    assert client.get("/static/style.css").status_code == 200
    assert 'href="/login"' in html
    assert 'href="/registre"' in html
    assert 'href="/admin/"' not in html

    client.post(
        "/login",
        data={"email": "anna@uab.cat", "contrasenya": "clau12345"},
    )
    html = client.get("/sales").get_data(as_text=True)

    assert "Anna" in html
    assert 'href="/sales"' in html
    assert 'href="/reserves"' in html
    assert 'href="/logout"' in html
    assert 'href="/admin/"' not in html

    client.get("/logout")
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )
    html = client.get("/admin/").get_data(as_text=True)

    assert 'href="/admin/"' in html
    assert 'href="/sales"' in html
    assert 'href="/reserves"' in html
    assert 'href="/logout"' in html
