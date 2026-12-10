# AGENTS.md — Directives per a OpenCode (UniSales)

## Entorn i Stack Tècnic
- Llenguatge: Python 3.11+
- Web: Flask amb plantilles Jinja2, HTML5, CSS propi i JavaScript sense frameworks
- Base de dades: SQLite amb el mòdul `sqlite3` (sense ORM), fitxer `data/unisales.db`
- Contrasenyes: `werkzeug.security` (ve amb Flask)
- Tests: pytest i pytest-flask
- Només es poden usar les llibreries de `requirements.txt`

## Estructura del projecte
- `run.py` arrenca l'aplicació
- `app/__init__.py` conté `create_app(config)`
- `app/db.py` connexió, creació de la base de dades i dades inicials
- `app/schema.sql` taules
- `app/auth.py`, `app/sales.py`, `app/reserves.py`, `app/admin.py` blueprints
- `app/templates/` i `app/static/`
- `tests/` un fitxer de test per blueprint, més `conftest.py`

## Comandes de Desenvolupament
- Executar aplicació: `python3 run.py` (http://localhost:5000)
- Executar tots els tests: `python3 -m pytest tests`
- Executar un test: `python3 -m pytest tests/test_auth.py`
- Instal·lar dependències: `pip install --user -r requirements.txt`

## Convencions de Codi
- Estil PEP8
- Codi, comentaris i missatges en català
- Els missatges per pantalla han de ser exactament els de `SPECIFICATIONS.md`
- Totes les consultes SQL porten paràmetres (`?`), mai text concatenat
- Els tests fan servir una base de dades temporal creada a `conftest.py`, mai `data/unisales.db`
- Els tests que depenen de la data fixen la data (no usen el rellotge)

## Regles de Gestió de Tasques (`TASKS.md`)
1. L'usuari et dirà de quin bloc són les tasques (Luka, Alexandre o Alex). Només treballes les d'aquest bloc.
2. Llegeix `TASKS.md` i busca la següent tasca del bloc amb estat `[ ]`.
3. Canvia-la a `[/]` abans de començar.
4. Fes només una tasca per torn.
5. Comprova que compleix els requisits i escenaris Gherkin de `SPECIFICATIONS.md` i que `python3 -m pytest tests` passa.
6. Quan estigui verificada, canvia-la a `[x]`.
7. Atura't i demana confirmació abans de la següent.
8. No facis `git commit` ni `git push`, ho fa l'usuari.

## Restriccions
- No instal·lis llibreries que no siguin a `requirements.txt`
- No modifiquis `SPECIFICATIONS.md`, només l'usuari. A `TASKS.md` només es canvien els símbols d'estat.
- No esborris ni reescriguis `data/unisales.db`
- No facis commit de `.env` ni de fitxers `.db`
- No trenquis tests d'iteracions anteriors (no regressió)
