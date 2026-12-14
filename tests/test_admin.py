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


def test_gs41_alta_de_sala_correcta(app, client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM sala WHERE nom = ?", ("C301",))
        db.commit()

    resposta = client.post(
        "/admin/sales",
        data={
            "nom": "C301",
            "capacitat": "8",
            "equipament": ["pissarra", "projector"],
        },
        follow_redirects=True,
    )
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Sala creada correctament" in html

    with app.app_context():
        db = get_db()
        sala = db.execute(
            "SELECT id, nom, capacitat, activa FROM sala WHERE nom = ?",
            ("C301",),
        ).fetchone()
        assert sala is not None
        assert sala["capacitat"] == 8
        assert sala["activa"] == 1
        equipaments = db.execute(
            "SELECT e.nom FROM sala_equipament se "
            "JOIN equipament e ON e.id = se.equipament_id "
            "WHERE se.sala_id = ? ORDER BY e.nom",
            (sala["id"],),
        ).fetchall()
        assert [fila["nom"] for fila in equipaments] == ["pissarra", "projector"]


def test_gs42_alta_de_sala_amb_dades_no_valides(app, client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    with app.app_context():
        db = get_db()
        abans = db.execute("SELECT COUNT(*) AS total FROM sala").fetchone()["total"]

    resposta_nom_buit = client.post(
        "/admin/sales",
        data={"nom": "", "capacitat": "6"},
        follow_redirects=True,
    )
    html_nom_buit = resposta_nom_buit.get_data(as_text=True)
    assert "Error: el nom és obligatori i la capacitat ha de ser un enter positiu" in html_nom_buit

    resposta_capacitat_0 = client.post(
        "/admin/sales",
        data={"nom": "C302", "capacitat": "0"},
        follow_redirects=True,
    )
    html_capacitat_0 = resposta_capacitat_0.get_data(as_text=True)
    assert "Error: el nom és obligatori i la capacitat ha de ser un enter positiu" in html_capacitat_0

    with app.app_context():
        db = get_db()
        despres = db.execute("SELECT COUNT(*) AS total FROM sala").fetchone()["total"]
    assert despres == abans


def test_gs43_alta_de_sala_amb_nom_repetit(app, client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    with app.app_context():
        db = get_db()
        abans = db.execute("SELECT COUNT(*) AS total FROM sala").fetchone()["total"]

    resposta = client.post(
        "/admin/sales",
        data={"nom": "A101", "capacitat": "6"},
        follow_redirects=True,
    )
    html = resposta.get_data(as_text=True)

    assert "Error: ja existeix una sala amb aquest nom" in html

    with app.app_context():
        db = get_db()
        despres = db.execute("SELECT COUNT(*) AS total FROM sala").fetchone()["total"]
        sala = db.execute(
            "SELECT capacitat FROM sala WHERE nom = ?", ("A101",)
        ).fetchone()
    assert despres == abans
    assert sala["capacitat"] == 4


def test_gs44_modificacio_d_una_sala_existent(app, client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    with app.app_context():
        db = get_db()
        sala_id = db.execute(
            "SELECT id, capacitat FROM sala WHERE nom = ?", ("A101",)
        ).fetchone()["id"]

    resposta = client.post(
        f"/admin/sales/{sala_id}/editar",
        data={
            "nom": "A101-Renovada",
            "capacitat": "12",
            "equipament": ["projector"],
        },
        follow_redirects=True,
    )
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Sala actualitzada correctament" in html

    with app.app_context():
        db = get_db()
        sala = db.execute(
            "SELECT nom, capacitat FROM sala WHERE id = ?", (sala_id,)
        ).fetchone()
        equipaments = db.execute(
            "SELECT e.nom FROM sala_equipament se "
            "JOIN equipament e ON e.id = se.equipament_id "
            "WHERE se.sala_id = ? ORDER BY e.nom",
            (sala_id,),
        ).fetchall()
    assert sala["nom"] == "A101-Renovada"
    assert sala["capacitat"] == 12
    assert [fila["nom"] for fila in equipaments] == ["projector"]


def test_gs45_desactivacio_i_reactivacio_d_una_sala(app, client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    with app.app_context():
        db = get_db()
        sala_id = db.execute(
            "SELECT id, activa FROM sala WHERE nom = ?", ("A101",)
        ).fetchone()["id"]

    resposta = client.post(
        f"/admin/sales/{sala_id}/estat", follow_redirects=True
    )
    html = resposta.get_data(as_text=True)
    assert "Estat de la sala actualitzat" in html
    with app.app_context():
        db = get_db()
        activa = db.execute(
            "SELECT activa FROM sala WHERE id = ?", (sala_id,)
        ).fetchone()["activa"]
    assert activa == 0

    resposta2 = client.post(
        f"/admin/sales/{sala_id}/estat", follow_redirects=True
    )
    html2 = resposta2.get_data(as_text=True)
    assert "Estat de la sala actualitzat" in html2
    with app.app_context():
        db = get_db()
        activa = db.execute(
            "SELECT activa FROM sala WHERE id = ?", (sala_id,)
        ).fetchone()["activa"]
    assert activa == 1


def test_gs46_panell_estadistiques_ocupacio_i_franges(app, client):
    client.post(
        "/login",
        data={"email": "admin@unisales.cat", "contrasenya": "admin1234"},
    )

    with app.app_context():
        db = get_db()
        a101 = db.execute("SELECT id FROM sala WHERE nom = ?", ("A101",)).fetchone()["id"]
        b201 = db.execute("SELECT id FROM sala WHERE nom = ?", ("B201",)).fetchone()["id"]
        usuari = db.execute("SELECT id FROM usuari WHERE email = ?", ("admin@unisales.cat",)).fetchone()["id"]
        db.execute(
            "INSERT INTO reserva (usuari_id, sala_id, data, hora_inici, hora_fi, estat, creada_el) "
            "VALUES (?, ?, '2026-03-11', 10, 12, 'activa', '2026-03-10 09:00:00')",
            (usuari, a101),
        )
        db.execute(
            "INSERT INTO reserva (usuari_id, sala_id, data, hora_inici, hora_fi, estat, creada_el) "
            "VALUES (?, ?, '2026-03-12', 10, 11, 'completada', '2026-03-10 09:00:00')",
            (usuari, b201),
        )
        db.execute(
            "INSERT INTO reserva (usuari_id, sala_id, data, hora_inici, hora_fi, estat, creada_el) "
            "VALUES (?, ?, '2026-03-13', 16, 17, 'activa', '2026-03-10 09:00:00')",
            (usuari, a101),
        )
        db.execute(
            "INSERT INTO reserva (usuari_id, sala_id, data, hora_inici, hora_fi, estat, creada_el) "
            "VALUES (?, ?, '2026-03-14', 10, 11, 'cancel·lada', '2026-03-10 09:00:00')",
            (usuari, a101),
        )
        db.commit()

    resposta = client.get("/admin/estadistiques")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "A101" in html
    assert "B201" in html

    # recompte per sala (cancel·lada no compta): A101=2, B201=1
    pos_a101 = html.find("A101")
    pos_b201 = html.find("B201")
    assert pos_a101 != -1 and pos_b201 != -1
    assert "2" in html[pos_a101:pos_a101 + 120]
    assert "1" in html[pos_b201:pos_b201 + 120]

    # franges ordenades per demanda: 10:00 (2) abans que 16:00 (1)
    pos_10 = html.find("10:00")
    pos_16 = html.find("16:00")
    assert pos_10 != -1 and pos_16 != -1
    assert pos_10 < pos_16
