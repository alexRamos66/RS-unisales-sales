# TASKS.md - UniSales

<!-- nota: numeració de tasques per bloc. Luka 1.1-1.19 i 2.1-2.19, Alexandre 1.20-1.39 i 2.20-2.39, Alex 1.40-1.59 i 2.40-2.59. les tasques del bloc de Luka van primer perquè la resta en depèn -->

## Increment 1: MVP

### Bloc Luka: base, usuaris i sales
- [x] Tasca 1.1: Crear l'estructura (`app/`, `app/templates/`, `app/static/`, `tests/`, `data/`), `run.py` i `create_app(config)` a `app/__init__.py` amb una plantilla `base.html` mínima. (RNF-02)
- [x] Tasca 1.2: Escriure `app/schema.sql` amb les taules `usuari`, `sala`, `equipament`, `sala_equipament` i `reserva` segons el classDiagram de la secció 3.1. (RF-01, RF-02)
- [x] Tasca 1.3: Implementar `app/db.py` amb la connexió i la creació automàtica de la base de dades si no existeix en arrencar. (RF-01, RF-02, RNF-01)
- [x] Tasca 1.4: Afegir a `app/db.py` les dades inicials: 6 sales, 3 equipaments i l'usuari `admin@unisales.cat` amb contrasenya `admin1234` (guardada amb hash). (RF-03, RF-08)
- [x] Tasca 1.5: Crear `tests/conftest.py` amb una app i una base de dades temporals, i les proves de GS-01 i GS-02 a `tests/test_db.py`. (RF-01, RF-02, RF-03, RNF-02)
- [x] Tasca 1.6: Implementar el registre a `app/auth.py` (ruta `/registre`, validacions i hash de la contrasenya) i la seva plantilla. (RF-04, RF-05, RF-06, RF-07, RF-08)
- [x] Tasca 1.7: Crear les proves de GS-03, GS-04, GS-05 i GS-06 a `tests/test_auth.py`. (RF-04 a RF-08)
- [x] Tasca 1.8: Implementar inici i tancament de sessió (`/login`, `/logout`) amb la sessió de Flask i la seva plantilla. (RF-09, RF-10, RF-11)
- [x] Tasca 1.9: Afegir a `tests/test_auth.py` les proves de GS-07, GS-08 i GS-09. (RF-09, RF-10, RF-11)
- [x] Tasca 1.10: Crear els decoradors `login_required` i `admin_required` i el blueprint `admin` amb la ruta `/admin/` (només la pàgina d'entrada). (RF-12, RF-13, RF-14)
- [x] Tasca 1.11: Crear `tests/test_admin.py` amb les proves de GS-10, GS-11 i GS-12. (RF-12, RF-13, RF-14)
- [x] Tasca 1.12: Implementar `app/sales.py` amb la ruta `/sales` que llista les sales actives ordenades per nom amb capacitat i equipament, i la seva plantilla. (RF-15)
- [x] Tasca 1.13: Crear `tests/test_sales.py` amb les proves de GS-13 i GS-14. (RF-15)
- [x] Tasca 1.14: Executar tots els tests (`python3 -m pytest tests`) i comprovar que passen. Després l'usuari fa push perquè Alexandre i Alex puguin començar. (tots els de Luka)

### Bloc Alexandre: reserves
(no es poden començar fins que acabi la 1.14)
- [x] Tasca 1.20: Crear el blueprint `reserves` a `app/reserves.py`, registrar-lo a `create_app` i afegir una funció `ara()` que retorni la data i hora actuals, o la de `app.config['ARA']` si existeix, perquè els tests puguin fixar-la. (RNF-02)
- [x] Tasca 1.21: Implementar la ruta `/reserves` (amb `login_required`) que llista les reserves de l'estudiant ordenades per data i hora d'inici, amb sala, data, franja i estat, i la seva plantilla. Afegir l'enllaç a `base.html`. (RF-27)
- [x] Tasca 1.22: Crear `tests/test_reserves.py` amb la prova de GS-28. (RF-27)
- [x] Tasca 1.23: Implementar la ruta `/reserves/nova` amb el formulari (sala activa, data, hora d'inici i hora de fi), la creació de la reserva amb estat `activa` i les validacions de camps buits, hores, horari, data passada i sala no disponible. (RF-20 a RF-25)
- [x] Tasca 1.24: Afegir a `tests/test_reserves.py` les proves de GS-20 a GS-25. (RF-20 a RF-25)
- [x] Tasca 1.25: Afegir a la creació la comprovació de solapament amb les reserves `activa` de la mateixa sala i el mateix dia. (RF-26)
- [x] Tasca 1.26: Afegir a `tests/test_reserves.py` les proves de GS-26 i GS-27. (RF-20, RF-26)
- [x] Tasca 1.27: Implementar la ruta `/reserves/<id>/cancelar` (POST) que cancel·la una reserva `activa` de l'estudiant i respon 403 si la reserva no és seva. Afegir el botó de cancel·lar al llistat. (RF-28, RF-29)
- [x] Tasca 1.28: Afegir a `tests/test_reserves.py` les proves de GS-29 i GS-30. (RF-28, RF-29)
- [x] Tasca 1.29: Executar tots els tests (`python3 -m pytest tests`) i comprovar que passen, també els del bloc de Luka (no regressió). (RF-20 a RF-29)

### Bloc Alex: administració i acabat visual
(pendent, tasques 1.40 en endavant, no es poden començar fins que acabi la 1.14)

## Increment 2: normes, filtres i estadístiques

### Bloc Luka: filtres de sales
- [ ] Tasca 2.1: Afegir a `/sales` el filtre `capacitat_min` amb la validació de valor i el seu missatge d'error. (RF-16, RF-19)
- [ ] Tasca 2.2: Afegir a `/sales` el filtre `equipament` (la sala ha de tenir tot l'equipament indicat). (RF-17)
- [ ] Tasca 2.3: Mostrar el missatge de cap resultat i afegir el formulari de filtres a la plantilla de `/sales`. (RF-18)
- [ ] Tasca 2.4: Afegir a `tests/test_sales.py` les proves de GS-15, GS-16, GS-17, GS-18 i GS-19. (RF-16 a RF-19)
- [ ] Tasca 2.5: Executar tots els tests i comprovar que els escenaris de l'increment 1 continuen passant (no regressió). Escriure `instruccions.txt`.

### Bloc Alexandre: normes d'ús
- [x] Tasca 2.20: Afegir a la creació de reserves les validacions de durada màxima de 2 hores i d'antelació màxima de 14 dies. (RF-30, RF-32)
- [ ] Tasca 2.21: Afegir a `tests/test_reserves.py` les proves de GS-31 i GS-33. (RF-30, RF-32)
- [ ] Tasca 2.22: Afegir a la creació de reserves el límit de 3 reserves `activa` per estudiant i la comprovació de solapament amb altres reserves `activa` del mateix estudiant en qualsevol sala. (RF-31, RF-34)
- [ ] Tasca 2.23: Afegir a `tests/test_reserves.py` les proves de GS-32 i GS-35. (RF-31, RF-34)
- [ ] Tasca 2.24: Fer que `/reserves` canviï a `completada` les reserves `activa` de l'estudiant que ja han acabat. (RF-33)
- [ ] Tasca 2.25: Afegir a `tests/test_reserves.py` la prova de GS-34. (RF-33)
- [ ] Tasca 2.26: Afegir la columna `penalitzat_fins` a la taula `usuari` de `app/schema.sql` (i afegir-la en arrencar si la base de dades ja existeix sense ella). Aplicar la penalització en cancel·lar amb menys d'una hora i el límit d'1 reserva activa mentre dura. (RF-35, RF-36)
- [ ] Tasca 2.27: Afegir a `tests/test_reserves.py` les proves de GS-36, GS-37 i GS-38. (RF-35, RF-36)
- [ ] Tasca 2.28: Revisar que les validacions de la creació es comproven en l'ordre de RF-37 i afegir la prova de GS-39. (RF-37)
- [ ] Tasca 2.29: Executar tots els tests i comprovar que els escenaris de l'increment 1 continuen passant (no regressió). (RF-20 a RF-37)

### Bloc Alex: panell d'administració i estadístiques
(pendent, tasques 2.40 en endavant)
