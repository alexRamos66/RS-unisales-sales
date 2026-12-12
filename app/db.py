import sqlite3
from pathlib import Path

from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA_PATH = Path(__file__).with_name("schema.sql")

SALES_INICIALS = [
    ("A101", 4),
    ("A102", 6),
    ("A103", 8),
    ("B201", 10),
    ("B202", 12),
    ("C301", 20),
]

EQUIPAMENTS_INICIALS = ["pissarra", "projector", "endolls"]

SALA_EQUIPAMENT_INICIAL = {
    "A101": ["pissarra", "endolls"],
    "A102": ["projector"],
    "A103": ["pissarra", "projector", "endolls"],
    "B201": ["projector", "pissarra"],
    "B202": ["projector", "endolls"],
    "C301": ["pissarra", "projector", "endolls"],
}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    database = current_app.config["DATABASE"]
    Path(database).parent.mkdir(parents=True, exist_ok=True)
    db = get_db()
    with open(SCHEMA_PATH, encoding="utf-8") as fitxer:
        db.executescript(fitxer.read())
    columnes = [
        fila["name"] for fila in db.execute("PRAGMA table_info(usuari)")
    ]
    if "penalitzat_fins" not in columnes:
        db.execute("ALTER TABLE usuari ADD COLUMN penalitzat_fins TEXT")
    db.commit()
    dades_inicials(db)


def dades_inicials(db):
    if db.execute("SELECT COUNT(*) FROM sala").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO sala (nom, capacitat) VALUES (?, ?)",
            SALES_INICIALS,
        )

    if db.execute("SELECT COUNT(*) FROM equipament").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO equipament (nom) VALUES (?)",
            [(nom,) for nom in EQUIPAMENTS_INICIALS],
        )

    if db.execute("SELECT COUNT(*) FROM sala_equipament").fetchone()[0] == 0:
        relacions = []
        for nom_sala, equipaments in SALA_EQUIPAMENT_INICIAL.items():
            sala_id = db.execute(
                "SELECT id FROM sala WHERE nom = ?", (nom_sala,)
            ).fetchone()["id"]
            for nom_equipament in equipaments:
                equipament_id = db.execute(
                    "SELECT id FROM equipament WHERE nom = ?", (nom_equipament,)
                ).fetchone()["id"]
                relacions.append((sala_id, equipament_id))
        db.executemany(
            "INSERT INTO sala_equipament (sala_id, equipament_id) VALUES (?, ?)",
            relacions,
        )

    existeix_admin = db.execute(
        "SELECT 1 FROM usuari WHERE email = ?", ("admin@unisales.cat",)
    ).fetchone()
    if existeix_admin is None:
        db.execute(
            "INSERT INTO usuari (nom, email, contrasenya_hash, rol) "
            "VALUES (?, ?, ?, ?)",
            (
                "Administrador",
                "admin@unisales.cat",
                generate_password_hash("admin1234"),
                "admin",
            ),
        )

    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
