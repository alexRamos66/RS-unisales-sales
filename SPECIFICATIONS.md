# SPECIFICATIONS.md — UniSales (v1.0)

## 1. Visió General
UniSales és una aplicació web per reservar sales d'estudi d'una facultat. Els estudiants consulten quines sales estan lliures, les reserven i les cancel·len. Un administrador gestiona les sales. El sistema evita reserves solapades i aplica normes d'ús perquè el repartiment sigui just.

<!-- nota: ens repartim la feina en 3 i cada un escriu la seva part. numeració reservada: Luka 01-19, Alexandre 20-39, Alex 40-59 (US, RF i GS) -->

## 2. User Stories (Històries d'Usuari)

### Luka: usuaris, sessió i sales
#### Iteració 1
- US-01: Com a visitant, vull registrar-me amb nom, correu i contrasenya per tal de poder reservar sales.
- US-02: Com a estudiant, vull iniciar i tancar sessió per tal que només jo pugui gestionar les meves reserves.
- US-03: Com a administrador, vull que el panell d'administració només el vegin els administradors per tal de protegir la gestió de les sales.
- US-04: Com a estudiant, vull veure la llista de sales amb la seva capacitat i equipament per tal de triar la que em convé.
#### Iteració 2
- US-05: Com a estudiant, vull filtrar les sales per capacitat mínima i per equipament per tal de trobar ràpid una sala adequada al meu grup.

### Alexandre: reserves
(pendent, ho escriu Alexandre amb US-20 en endavant)

### Alex: administració i estadístiques
(pendent, ho escriu Alex amb US-40 en endavant)

## 3. Models (Mermaid)

### 3.1 Model de dades (classDiagram)
```mermaid
classDiagram
    class Usuari {
        +int id
        +string nom
        +string email
        +string contrasenya_hash
        +string rol
        +string data_alta
    }
    class Sala {
        +int id
        +string nom
        +int capacitat
        +bool activa
    }
    class Equipament {
        +int id
        +string nom
    }
    class Reserva {
        +int id
        +int usuari_id
        +int sala_id
        +string data
        +int hora_inici
        +int hora_fi
        +string estat
        +string creada_el
    }
    Usuari "1" --> "0..*" Reserva : fa
    Sala "1" --> "0..*" Reserva : rep
    Sala "0..*" -- "0..*" Equipament : té
```
notes del model:
- `rol` pot ser `estudiant` (per defecte) o `admin`.
- `email` és únic i `nom` de la sala també.
- `data` va en format `AAAA-MM-DD`. `hora_inici` i `hora_fi` són hores senceres (franges d'una hora, de 8 a 21).
- `estat` de la reserva pot ser `activa`, `cancel·lada` o `completada`.
- la relació sala-equipament és molts a molts, a la base de dades és la taula `sala_equipament`.
- les sales tenen `activa` per poder-les amagar sense esborrar les reserves antigues.

### 3.2 Diagrama de seqüència (sequenceDiagram)
(pendent, Alexandre: crear una reserva)

### 3.3 Diagrama d'estats (stateDiagram-v2)
(pendent, Alex: cicle de vida d'una reserva)

## 4. Requisits

### Luka, iteració 1 (v1.0)
- RF-01 : El sistema UniSales ha de guardar totes les dades en una base de dades SQLite local (`data/unisales.db`).
- RF-02 : Si el fitxer `data/unisales.db` no existeix en arrencar, el sistema UniSales ha de crear-lo amb les taules `usuari`, `sala`, `equipament`, `sala_equipament` i `reserva`.
- RF-03 : Quan el sistema UniSales crea una base de dades nova, ha de carregar-hi 6 sales, 3 equipaments (`pissarra`, `projector`, `endolls`) i un usuari administrador amb correu `admin@unisales.cat`.
- RF-04 : El sistema UniSales ha de proveir al visitant la capacitat de registrar-se des de la pàgina `/registre` indicant nom, correu i contrasenya, i ha de crear l'usuari amb rol `estudiant`.
- RF-05 : Si el nom, el correu o la contrasenya del registre estan buits, el sistema UniSales ha de mostrar el missatge `Error: tots els camps són obligatoris` i no ha de crear cap usuari.
- RF-06 : Si el correu del registre ja pertany a un usuari, el sistema UniSales ha de mostrar el missatge `Error: aquest correu ja està registrat` i no ha de crear cap usuari.
- RF-07 : Si la contrasenya del registre té menys de 8 caràcters, el sistema UniSales ha de mostrar el missatge `Error: la contrasenya ha de tenir almenys 8 caràcters` i no ha de crear cap usuari.
- RF-08 : El sistema UniSales no ha de guardar mai cap contrasenya en text pla, només el seu hash.
- RF-09 : El sistema UniSales ha de proveir a l'usuari registrat la capacitat d'iniciar sessió des de `/login` amb correu i contrasenya, i després ha de redirigir-lo a `/sales`.
- RF-10 : Si el correu o la contrasenya de l'inici de sessió no són correctes, el sistema UniSales ha de mostrar el missatge `Error: correu o contrasenya incorrectes` i no ha d'iniciar cap sessió.
- RF-11 : El sistema UniSales ha de proveir a l'usuari amb sessió iniciada la capacitat de tancar-la des de `/logout`, i després ha de redirigir-lo a `/login` amb el missatge `Sessió tancada`.
- RF-12 : Si un visitant sense sessió iniciada demana una pàgina protegida (`/sales`, `/reserves` o `/admin/`), el sistema UniSales ha de redirigir-lo a `/login`.
- RF-13 : El sistema UniSales ha de permetre l'accés a les rutes `/admin/` només als usuaris amb rol `admin`.
- RF-14 : Si un usuari amb rol `estudiant` demana una ruta `/admin/`, el sistema UniSales ha de respondre amb el codi 403 i el missatge `Accés no permès`.
- RF-15 : El sistema UniSales ha de proveir a l'estudiant la capacitat de veure a `/sales` la llista de sales actives, ordenada per nom, amb el nom, la capacitat i l'equipament de cada una.

### Luka, iteració 2 (v2.0)
- RF-16 : El sistema UniSales ha de proveir a l'estudiant la capacitat de filtrar les sales de `/sales` per capacitat mínima mitjançant el paràmetre `capacitat_min`, de manera que només es mostrin les sales amb capacitat igual o superior.
- RF-17 : El sistema UniSales ha de proveir a l'estudiant la capacitat de filtrar les sales de `/sales` per equipament mitjançant el paràmetre `equipament`, de manera que només es mostrin les sales que tenen tot l'equipament indicat.
- RF-18 : Si cap sala compleix els filtres indicats, el sistema UniSales ha de mostrar el missatge `No s'han trobat sales amb els criteris indicats.`
- RF-19 : Si el valor de `capacitat_min` no és un enter positiu, el sistema UniSales ha de mostrar el missatge `Error: la capacitat mínima ha de ser un enter positiu` i no ha de filtrar.

### Requisits no funcionals (Luka)
- RNF-01 : El sistema UniSales ha d'executar totes les consultes SQL amb paràmetres, sense concatenar text d'entrada de l'usuari.
- RNF-02 : El sistema UniSales ha de poder-se provar amb una base de dades temporal diferent de `data/unisales.db`.

### Alexandre: reserves
(pendent, RF-20 en endavant)

### Alex: administració i estadístiques
(pendent, RF-40 en endavant)

## 5. Criteris d'acceptació i proves (Gherkin scenarios)

### Luka, iteració 1 (v1.0)
- GS-01: Creació de la base de dades (RF-01, RF-02)
  Atès que el fitxer `data/unisales.db` no existeix
  quan s'arrenca l'aplicació
  aleshores el fitxer `data/unisales.db` queda creat
  i conté les taules `usuari`, `sala`, `equipament`, `sala_equipament` i `reserva`.

- GS-02: Dades inicials (RF-03)
  Atès que el fitxer `data/unisales.db` no existeix
  quan s'arrenca l'aplicació
  aleshores la taula `sala` conté 6 sales
  i la taula `equipament` conté `pissarra`, `projector` i `endolls`
  i existeix un usuari amb correu `admin@unisales.cat` i rol `admin`.

- GS-03: Registre correcte (RF-04, RF-08)
  Atès que no existeix cap usuari amb el correu `anna@uab.cat`
  quan el visitant envia el formulari de `/registre` amb nom `Anna`, correu `anna@uab.cat` i contrasenya `clau12345`
  aleshores el sistema crea l'usuari amb rol `estudiant`
  i el redirigeix a `/login` amb el missatge `Compte creat correctament`
  i el valor guardat com a contrasenya és diferent de `clau12345`.

- GS-04: Registre amb camps buits (RF-05)
  Atès que la taula `usuari` només conté l'administrador
  quan el visitant envia el formulari de `/registre` amb el nom buit, correu `anna@uab.cat` i contrasenya `clau12345`
  aleshores el sistema mostra `Error: tots els camps són obligatoris`
  i la taula `usuari` continua tenint un sol usuari.

- GS-05: Registre amb correu repetit (RF-06)
  Atès que existeix un usuari amb el correu `anna@uab.cat`
  quan el visitant envia el formulari de `/registre` amb nom `Anna 2`, correu `anna@uab.cat` i contrasenya `clau12345`
  aleshores el sistema mostra `Error: aquest correu ja està registrat`
  i no es crea cap usuari nou.

- GS-06: Registre amb contrasenya curta (RF-07)
  Atès que no existeix cap usuari amb el correu `pau@uab.cat`
  quan el visitant envia el formulari de `/registre` amb nom `Pau`, correu `pau@uab.cat` i contrasenya `abc123`
  aleshores el sistema mostra `Error: la contrasenya ha de tenir almenys 8 caràcters`
  i no es crea cap usuari nou.

- GS-07: Inici de sessió correcte (RF-09)
  Atès que existeix un usuari amb correu `anna@uab.cat` i contrasenya `clau12345`
  quan envia el formulari de `/login` amb aquestes dades
  aleshores el sistema el redirigeix a `/sales`
  i la sessió queda iniciada.

- GS-08: Inici de sessió amb dades incorrectes (RF-10)
  Atès que existeix un usuari amb correu `anna@uab.cat` i contrasenya `clau12345`
  quan envia el formulari de `/login` amb correu `anna@uab.cat` i contrasenya `altra12345`
  aleshores el sistema mostra `Error: correu o contrasenya incorrectes`
  i no hi ha cap sessió iniciada.

- GS-09: Tancar sessió (RF-11)
  Atès que l'estudiant Anna té la sessió iniciada
  quan demana `/logout`
  aleshores el sistema la redirigeix a `/login` amb el missatge `Sessió tancada`
  i si després demana `/sales` torna a `/login`.

- GS-10: Pàgina protegida sense sessió (RF-12)
  Atès que cap usuari ha iniciat sessió
  quan un visitant demana `/sales`
  aleshores el sistema el redirigeix a `/login`.

- GS-11: Estudiant al panell d'administració (RF-13, RF-14)
  Atès que l'estudiant Anna té la sessió iniciada
  quan demana `/admin/`
  aleshores el sistema respon amb el codi 403
  i mostra `Accés no permès`.

- GS-12: Administrador al panell d'administració (RF-13)
  Atès que l'usuari `admin@unisales.cat` té la sessió iniciada
  quan demana `/admin/`
  aleshores el sistema respon amb el codi 200.

- GS-13: Llistat de sales (RF-15)
  Atès que la base de dades conté les sales següents, totes actives:
    | nom  | capacitat | equipament           |
    | B201 | 10        | projector, pissarra  |
    | A101 | 4         | pissarra, endolls    |
  i l'estudiant Anna té la sessió iniciada
  quan demana `/sales`
  aleshores el sistema mostra primer la sala A101 (capacitat 4, pissarra i endolls)
  i després la sala B201 (capacitat 10, projector i pissarra).

- GS-14: Sala inactiva no apareix (RF-15)
  Atès que la sala `A102` té `activa` igual a 0
  i l'estudiant Anna té la sessió iniciada
  quan demana `/sales`
  aleshores el sistema no mostra la sala `A102`.

### Luka, iteració 2 (v2.0)
- GS-15: Filtre per capacitat mínima (RF-16)
  Atès que hi ha les sales A101 (capacitat 4), A102 (capacitat 6) i B201 (capacitat 10)
  i l'estudiant Anna té la sessió iniciada
  quan demana `/sales?capacitat_min=6`
  aleshores el sistema mostra A102 i B201
  i no mostra A101.

- GS-16: Filtre per equipament (RF-17)
  Atès que A101 té `pissarra` i `endolls`, A102 té `projector` i B201 té `projector` i `pissarra`
  i l'estudiant Anna té la sessió iniciada
  quan demana `/sales?equipament=projector&equipament=pissarra`
  aleshores el sistema mostra només B201.

- GS-17: Filtre sense resultats (RF-18)
  Atès que la sala més gran té capacitat 12
  i l'estudiant Anna té la sessió iniciada
  quan demana `/sales?capacitat_min=50`
  aleshores el sistema mostra `No s'han trobat sales amb els criteris indicats.`

- GS-18: Capacitat mínima no vàlida (RF-19)
  Atès que l'estudiant Anna té la sessió iniciada
  quan demana `/sales?capacitat_min=abc`
  aleshores el sistema mostra `Error: la capacitat mínima ha de ser un enter positiu`
  i no aplica cap filtre.

- GS-19: Capacitat mínima negativa (RF-19)
  Atès que l'estudiant Anna té la sessió iniciada
  quan demana `/sales?capacitat_min=-3`
  aleshores el sistema mostra `Error: la capacitat mínima ha de ser un enter positiu`.

### Alexandre: reserves
(pendent, GS-20 en endavant)

### Alex: administració i estadístiques
(pendent, GS-40 en endavant)

## 6. Històric de versions
| Versió | Iteració | Contingut incorporat |
|--------|----------|----------------------|
| v1.0   | 1        | Luka: US-01 a US-04, RF-01 a RF-15, RNF-01, RNF-02, GS-01 a GS-14. Base de dades, registre, sessió, rol admin i llistat de sales. |
| v2.0   | 2        | Luka: US-05, RF-16 a RF-19, GS-15 a GS-19. Filtres de sales. |

(Alexandre i Alex afegeixen aquí les seves files)

## 7. Traçabilitat requisits → escenaris (Luka)
| Requisit | Escenaris |
|----------|-----------|
| RF-01, RF-02 | GS-01 |
| RF-03 | GS-02 |
| RF-04 | GS-03 |
| RF-05 | GS-04 |
| RF-06 | GS-05 |
| RF-07 | GS-06 |
| RF-08 | GS-03 |
| RF-09 | GS-07 |
| RF-10 | GS-08 |
| RF-11 | GS-09 |
| RF-12 | GS-10 |
| RF-13 | GS-11, GS-12 |
| RF-14 | GS-11 |
| RF-15 | GS-13, GS-14 |
| RF-16 | GS-15 |
| RF-17 | GS-16 |
| RF-18 | GS-17 |
| RF-19 | GS-18, GS-19 |
| RNF-01 | tots els que toquen la base de dades |
| RNF-02 | tots (els tests usen una base temporal) |
