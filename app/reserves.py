from datetime import datetime, timedelta

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from app.auth import get_usuari_actual, login_required
from app.db import get_db

bp = Blueprint("reserves", __name__)


def ara():
    return current_app.config.get("ARA") or datetime.now()


def _sales_actives():
    return get_db().execute(
        "SELECT id, nom, capacitat FROM sala WHERE activa = 1 ORDER BY nom"
    ).fetchall()


@bp.route("/reserves")
@login_required
def llistat():
    db = get_db()
    usuari = get_usuari_actual()

    ara_actual = ara()
    actives = db.execute(
        "SELECT id, data, hora_fi FROM reserva "
        "WHERE usuari_id = ? AND estat = 'activa'",
        (usuari["id"],),
    ).fetchall()

    completades = []
    for fila in actives:
        fi = datetime.strptime(fila["data"], "%Y-%m-%d").replace(
            hour=fila["hora_fi"]
        )
        if fi < ara_actual:
            completades.append((fila["id"],))

    if completades:
        db.executemany(
            "UPDATE reserva SET estat = 'completada' WHERE id = ?",
            completades,
        )
        db.commit()

    files = db.execute(
        "SELECT r.id, r.data, r.hora_inici, r.hora_fi, r.estat, s.nom AS sala "
        "FROM reserva r "
        "JOIN sala s ON s.id = r.sala_id "
        "WHERE r.usuari_id = ? "
        "ORDER BY r.data, r.hora_inici",
        (usuari["id"],),
    ).fetchall()

    reserves = [
        {
            "id": fila["id"],
            "sala": fila["sala"],
            "data": fila["data"],
            "franja": "{:02d}:00 - {:02d}:00".format(
                fila["hora_inici"], fila["hora_fi"]
            ),
            "estat": fila["estat"],
        }
        for fila in files
    ]

    return render_template("reserves/llistat.html", reserves=reserves)


@bp.route("/reserves/nova", methods=("GET", "POST"))
@login_required
def nova():
    db = get_db()

    if request.method == "POST":
        usuari = get_usuari_actual()
        sala = request.form.get("sala", "").strip()
        data = request.form.get("data", "").strip()
        hora_inici = request.form.get("hora_inici", "").strip()
        hora_fi = request.form.get("hora_fi", "").strip()

        error = None
        data_dt = None

        if not sala or not data or not hora_inici or not hora_fi:
            error = "Error: tots els camps són obligatoris"

        if error is None:
            try:
                hora_inici = int(hora_inici)
                hora_fi = int(hora_fi)
            except ValueError:
                error = "Error: tots els camps són obligatoris"

        if error is None and hora_fi <= hora_inici:
            error = "Error: l'hora de fi ha de ser posterior a l'hora d'inici"

        if error is None and (hora_inici < 8 or hora_fi > 21):
            error = "Error: l'horari de reserva és de 8 a 21"

        if error is None:
            try:
                data_dt = datetime.strptime(data, "%Y-%m-%d")
            except ValueError:
                error = "Error: no es pot reservar en una data passada"
            else:
                inici = data_dt.replace(hour=hora_inici)
                if inici < ara():
                    error = "Error: no es pot reservar en una data passada"

        if error is None:
            sala_fila = db.execute(
                "SELECT id, activa FROM sala WHERE id = ?", (sala,)
            ).fetchone()
            if sala_fila is None or sala_fila["activa"] != 1:
                error = "Error: la sala no està disponible"

        if error is None:
            solapament = db.execute(
                "SELECT 1 FROM reserva "
                "WHERE sala_id = ? AND data = ? AND estat = 'activa' "
                "AND hora_inici < ? AND hora_fi > ?",
                (sala_fila["id"], data, hora_fi, hora_inici),
            ).fetchone()
            if solapament is not None:
                error = "Error: la sala ja està reservada en aquesta franja"

        if error is None and (hora_fi - hora_inici) > 2:
            error = "Error: una reserva no pot durar més de 2 hores"

        if error is None:
            actives = db.execute(
                "SELECT COUNT(*) FROM reserva "
                "WHERE usuari_id = ? AND estat = 'activa'",
                (usuari["id"],),
            ).fetchone()[0]
            if actives >= 3:
                error = "Error: ja tens el màxim de reserves actives"

        if error is None and (data_dt.date() - ara().date()).days > 14:
            error = (
                "Error: només es pot reservar amb 14 dies d'antelació com a "
                "màxim"
            )

        if error is None:
            solapament_estudiant = db.execute(
                "SELECT 1 FROM reserva "
                "WHERE usuari_id = ? AND data = ? AND estat = 'activa' "
                "AND hora_inici < ? AND hora_fi > ?",
                (usuari["id"], data, hora_fi, hora_inici),
            ).fetchone()
            if solapament_estudiant is not None:
                error = "Error: ja tens una reserva en aquesta franja"

        if error is None:
            avui = ara().date().isoformat()
            penalitzat_fins = usuari["penalitzat_fins"]
            if (
                penalitzat_fins
                and penalitzat_fins >= avui
                and actives >= 1
            ):
                error = (
                    "Error: estàs penalitzat i només pots tenir 1 reserva "
                    "activa"
                )

        if error is None:
            db.execute(
                "INSERT INTO reserva "
                "(usuari_id, sala_id, data, hora_inici, hora_fi) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    usuari["id"],
                    sala_fila["id"],
                    data,
                    hora_inici,
                    hora_fi,
                ),
            )
            db.commit()
            flash("Reserva creada correctament")
            return redirect(url_for("reserves.llistat"))

        flash(error)

    return render_template("reserves/nova.html", sales=_sales_actives())


@bp.route("/reserves/<int:reserva_id>/cancelar", methods=("POST",))
@login_required
def cancelar(reserva_id):
    db = get_db()
    usuari = get_usuari_actual()

    reserva = db.execute(
        "SELECT id, usuari_id, data, hora_inici, estat FROM reserva "
        "WHERE id = ?",
        (reserva_id,),
    ).fetchone()

    if reserva is None or reserva["usuari_id"] != usuari["id"]:
        return "Accés no permès", 403

    db.execute(
        "UPDATE reserva SET estat = 'cancel·lada' "
        "WHERE id = ? AND estat = 'activa'",
        (reserva_id,),
    )

    tardana = False
    if reserva["estat"] == "activa":
        inici = datetime.strptime(reserva["data"], "%Y-%m-%d").replace(
            hour=reserva["hora_inici"]
        )
        tardana = inici - ara() < timedelta(hours=1)

    if tardana:
        fins = (ara().date() + timedelta(days=7)).isoformat()
        db.execute(
            "UPDATE usuari SET penalitzat_fins = ? WHERE id = ?",
            (fins, usuari["id"]),
        )
        db.commit()
        flash(
            "Reserva cancel·lada. Penalització: durant 7 dies només pots "
            "tenir 1 reserva activa"
        )
    else:
        db.commit()
        flash("Reserva cancel·lada correctament")

    return redirect(url_for("reserves.llistat"))
