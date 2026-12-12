import html
from datetime import datetime

from werkzeug.security import generate_password_hash

from app.db import get_db


def _crear_usuari(app, nom, email, contrasenya):
    with app.app_context():
        db = get_db()
        cursor = db.execute(
            "INSERT INTO usuari (nom, email, contrasenya_hash, rol) "
            "VALUES (?, ?, ?, ?)",
            (nom, email, generate_password_hash(contrasenya), "estudiant"),
        )
        db.commit()
        return cursor.lastrowid


def _iniciar_sessio(client, email, contrasenya):
    client.post(
        "/login",
        data={"email": email, "contrasenya": contrasenya},
    )


def _crear_reserva(
    app, usuari_id, sala_nom, data, hora_inici, hora_fi, estat="activa"
):
    with app.app_context():
        db = get_db()
        sala_id = db.execute(
            "SELECT id FROM sala WHERE nom = ?", (sala_nom,)
        ).fetchone()["id"]
        cursor = db.execute(
            "INSERT INTO reserva "
            "(usuari_id, sala_id, data, hora_inici, hora_fi, estat) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (usuari_id, sala_id, data, hora_inici, hora_fi, estat),
        )
        db.commit()
        return cursor.lastrowid


def test_gs28_llistat_de_les_meves_reserves(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    pau_id = _crear_usuari(app, "Pau", "pau@uab.cat", "clau12345")

    _crear_reserva(app, anna_id, "B201", "2026-03-12", 9, 10)
    _crear_reserva(app, anna_id, "A101", "2026-03-11", 16, 17)
    _crear_reserva(app, pau_id, "A101", "2026-03-11", 10, 11)

    _iniciar_sessio(client, "anna@uab.cat", "clau12345")

    resposta = client.get("/reserves")
    pagina = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert pagina.index("A101") < pagina.index("B201")
    assert "2026-03-11" in pagina
    assert "2026-03-12" in pagina
    assert "16:00 - 17:00" in pagina
    assert "10:00 - 11:00" not in pagina
    assert pagina.count("A101") == 1


def _id_sala(app, nom):
    with app.app_context():
        return get_db().execute(
            "SELECT id FROM sala WHERE nom = ?", (nom,)
        ).fetchone()["id"]


def _total_reserves(app):
    with app.app_context():
        return get_db().execute("SELECT COUNT(*) FROM reserva").fetchone()[0]


def _total_actives(app):
    with app.app_context():
        return get_db().execute(
            "SELECT COUNT(*) FROM reserva WHERE estat = 'activa'"
        ).fetchone()[0]


def _set_penalitzacio(app, usuari_id, data):
    with app.app_context():
        db = get_db()
        db.execute(
            "UPDATE usuari SET penalitzat_fins = ? WHERE id = ?",
            (data, usuari_id),
        )
        db.commit()


def _missatges(client):
    with client.session_transaction() as sessio:
        return [text for _, text in sessio.get("_flashes", [])]


def _pagina(resposta):
    return html.unescape(resposta.get_data(as_text=True))


def test_gs20_reserva_correcta(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "10",
            "hora_fi": "12",
        },
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/reserves")
    assert "Reserva creada correctament" in _missatges(client)

    with app.app_context():
        reserva = get_db().execute(
            "SELECT * FROM reserva WHERE sala_id = ?", (sala_id,)
        ).fetchone()

    assert reserva is not None
    assert reserva["estat"] == "activa"
    assert reserva["hora_inici"] == 10
    assert reserva["hora_fi"] == 12


def test_gs21_reserva_amb_camps_buits(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "10",
            "hora_fi": "",
        },
    )

    assert "Error: tots els camps són obligatoris" in _pagina(resposta)
    assert _total_reserves(app) == 0


def test_gs22_hora_de_fi_no_posterior_a_l_inici(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "12",
            "hora_fi": "12",
        },
    )

    assert (
        "Error: l'hora de fi ha de ser posterior a l'hora d'inici"
        in _pagina(resposta)
    )
    assert _total_reserves(app) == 0


def test_gs23_reserva_fora_d_horari(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "20",
            "hora_fi": "22",
        },
    )

    assert "Error: l'horari de reserva és de 8 a 21" in _pagina(resposta)
    assert _total_reserves(app) == 0


def test_gs24_reserva_en_una_data_passada(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-09",
            "hora_inici": "10",
            "hora_fi": "11",
        },
    )

    assert "Error: no es pot reservar en una data passada" in _pagina(resposta)
    assert _total_reserves(app) == 0


def test_gs25_reserva_d_una_sala_inactiva(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A102")
    with app.app_context():
        get_db().execute(
            "UPDATE sala SET activa = 0 WHERE id = ?", (sala_id,)
        )
        get_db().commit()

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "10",
            "hora_fi": "11",
        },
    )

    assert "Error: la sala no està disponible" in _pagina(resposta)
    assert _total_reserves(app) == 0


def test_gs26_sala_ja_reservada_en_la_franja(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    pau_id = _crear_usuari(app, "Pau", "pau@uab.cat", "clau12345")
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _crear_reserva(app, pau_id, "A101", "2026-03-11", 10, 12)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "11",
            "hora_fi": "13",
        },
    )

    assert (
        "Error: la sala ja està reservada en aquesta franja"
        in _pagina(resposta)
    )
    assert _total_reserves(app) == 1


def test_gs27_franges_seguides_no_se_solapen(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    pau_id = _crear_usuari(app, "Pau", "pau@uab.cat", "clau12345")
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _crear_reserva(app, pau_id, "A101", "2026-03-11", 10, 12)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "12",
            "hora_fi": "13",
        },
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/reserves")
    assert "Reserva creada correctament" in _missatges(client)
    assert _total_reserves(app) == 2

    with app.app_context():
        nova = get_db().execute(
            "SELECT * FROM reserva WHERE usuari_id = ? AND hora_inici = ?",
            (anna_id, 12),
        ).fetchone()

    assert nova is not None
    assert nova["hora_fi"] == 13


def test_gs29_cancel_lar_una_reserva_propia(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    reserva_id = _crear_reserva(app, anna_id, "A101", "2026-03-11", 10, 12)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")

    resposta = client.post(f"/reserves/{reserva_id}/cancelar")

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/reserves")
    assert "Reserva cancel·lada correctament" in _missatges(client)

    with app.app_context():
        estat = get_db().execute(
            "SELECT estat FROM reserva WHERE id = ?", (reserva_id,)
        ).fetchone()["estat"]

    assert estat == "cancel·lada"


def test_gs30_cancel_lar_una_reserva_d_un_altre(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    pau_id = _crear_usuari(app, "Pau", "pau@uab.cat", "clau12345")
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    reserva_id = _crear_reserva(app, pau_id, "A101", "2026-03-11", 10, 12)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")

    resposta = client.post(f"/reserves/{reserva_id}/cancelar")

    assert resposta.status_code == 403
    assert "Accés no permès" in _pagina(resposta)

    with app.app_context():
        estat = get_db().execute(
            "SELECT estat FROM reserva WHERE id = ?", (reserva_id,)
        ).fetchone()["estat"]

    assert estat == "activa"


def test_gs31_reserva_de_mes_de_2_hores(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "10",
            "hora_fi": "13",
        },
    )

    assert (
        "Error: una reserva no pot durar més de 2 hores" in _pagina(resposta)
    )
    assert _total_reserves(app) == 0


def test_gs33_reserva_amb_massa_antelacio(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-25",
            "hora_inici": "10",
            "hora_fi": "11",
        },
    )

    assert (
        "Error: només es pot reservar amb 14 dies d'antelació com a màxim"
        in _pagina(resposta)
    )
    assert _total_reserves(app) == 0


def test_gs32_maxim_de_reserves_actives(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _crear_reserva(app, anna_id, "A101", "2026-03-11", 10, 11)
    _crear_reserva(app, anna_id, "A101", "2026-03-12", 10, 11)
    _crear_reserva(app, anna_id, "A101", "2026-03-13", 10, 11)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "B201")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-14",
            "hora_inici": "10",
            "hora_fi": "11",
        },
    )

    assert "Error: ja tens el màxim de reserves actives" in _pagina(resposta)
    assert _total_actives(app) == 3


def test_gs35_dues_reserves_a_la_mateixa_hora_en_sales_diferents(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _crear_reserva(app, anna_id, "A101", "2026-03-11", 10, 12)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "B201")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-11",
            "hora_inici": "11",
            "hora_fi": "12",
        },
    )

    assert "Error: ja tens una reserva en aquesta franja" in _pagina(resposta)
    assert _total_reserves(app) == 1


def test_gs34_reserves_passades_es_completen(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 12, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    primera_id = _crear_reserva(app, anna_id, "A101", "2026-03-10", 9, 11)
    segona_id = _crear_reserva(app, anna_id, "B201", "2026-03-10", 13, 14)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")

    resposta = client.get("/reserves")
    pagina = _pagina(resposta)

    assert resposta.status_code == 200

    bloc_primera = pagina[
        pagina.index("09:00 - 11:00") : pagina.index("13:00 - 14:00")
    ]
    bloc_segona = pagina[pagina.index("13:00 - 14:00") :]

    assert "completada" in bloc_primera
    assert "activa" in bloc_segona

    with app.app_context():
        db = get_db()
        estat_primera = db.execute(
            "SELECT estat FROM reserva WHERE id = ?", (primera_id,)
        ).fetchone()["estat"]
        estat_segona = db.execute(
            "SELECT estat FROM reserva WHERE id = ?", (segona_id,)
        ).fetchone()["estat"]

    assert estat_primera == "completada"
    assert estat_segona == "activa"


def test_gs36_cancel_lacio_amb_menys_d_una_hora(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 10, 30)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    reserva_id = _crear_reserva(app, anna_id, "A101", "2026-03-10", 11, 12)
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")

    resposta = client.post(f"/reserves/{reserva_id}/cancelar")

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/reserves")
    assert (
        "Reserva cancel·lada. Penalització: durant 7 dies només pots tenir "
        "1 reserva activa"
    ) in _missatges(client)

    with app.app_context():
        db = get_db()
        estat = db.execute(
            "SELECT estat FROM reserva WHERE id = ?", (reserva_id,)
        ).fetchone()["estat"]
        penalitzat_fins = db.execute(
            "SELECT penalitzat_fins FROM usuari WHERE id = ?", (anna_id,)
        ).fetchone()["penalitzat_fins"]

    assert estat == "cancel·lada"
    assert penalitzat_fins == "2026-03-17"


def test_gs37_estudiant_penalitzat_amb_una_reserva_activa(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _crear_reserva(app, anna_id, "A101", "2026-03-11", 10, 11)
    _set_penalitzacio(app, anna_id, "2026-03-15")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "B201")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-12",
            "hora_inici": "10",
            "hora_fi": "11",
        },
    )

    assert (
        "Error: estàs penalitzat i només pots tenir 1 reserva activa"
        in _pagina(resposta)
    )
    assert _total_actives(app) == 1


def test_gs38_penalitzacio_acabada(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    anna_id = _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _crear_reserva(app, anna_id, "A101", "2026-03-11", 10, 11)
    _set_penalitzacio(app, anna_id, "2026-03-09")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "B201")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-12",
            "hora_inici": "10",
            "hora_fi": "11",
        },
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"].endswith("/reserves")
    assert "Reserva creada correctament" in _missatges(client)
    assert _total_actives(app) == 2


def test_gs39_nomes_es_mostra_el_primer_error(app, client):
    app.config["ARA"] = datetime(2026, 3, 10, 9, 0)
    _crear_usuari(app, "Anna", "anna@uab.cat", "clau12345")
    _iniciar_sessio(client, "anna@uab.cat", "clau12345")
    sala_id = _id_sala(app, "A101")

    resposta = client.post(
        "/reserves/nova",
        data={
            "sala": str(sala_id),
            "data": "2026-03-09",
            "hora_inici": "12",
            "hora_fi": "10",
        },
    )

    pagina = _pagina(resposta)

    assert "Error: l'hora de fi ha de ser posterior a l'hora d'inici" in pagina
    assert "Error: no es pot reservar en una data passada" not in pagina
    assert _total_reserves(app) == 0
