# SPECIFICATIONS.md — UniSales (v2.0)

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
#### Iteració 1
- US-20: Com a estudiant, vull reservar una sala indicant el dia i la franja horària per tal de tenir un lloc garantit on estudiar.
- US-21: Com a estudiant, vull saber per què no s'ha pogut fer una reserva per tal de corregir les dades i tornar-ho a provar.
- US-22: Com a estudiant, vull veure la llista de les meves reserves per tal de recordar quan i on tinc sala.
- US-23: Com a estudiant, vull cancel·lar una reserva meva per tal d'alliberar la sala si ja no la necessito.
#### Iteració 2
- US-24: Com a estudiant, vull que cada reserva tingui una durada màxima i que ningú pugui acumular massa reserves actives per tal que tots els estudiants tinguin l'oportunitat de reservar.
- US-25: Com a estudiant, vull poder reservar fins a 14 dies abans per tal de planificar l'estudi sense que les sales quedin bloquejades amb molta antelació.
- US-26: Com a estudiant, vull que les reserves ja passades apareguin com a completades per tal de distingir-les de les que encara tinc pendents.
- US-27: Com a estudiant, vull que el sistema no em deixi tenir dues reserves a la mateixa hora en sales diferents per tal de no ocupar sales que no puc fer servir.
- US-28: Com a estudiant, vull que qui cancel·la una reserva amb menys d'una hora d'antelació tingui una penalització per tal que les sales no quedin buides a l'últim moment.

### Alex: administració i estadístiques
#### Iteració 1
- US-40: Com a usuari de l'aplicació, vull una interfície visual clara i un menú de navegació adaptat al meu estat de sessió i al meu rol per tal de moure'm còmodament per UniSales.
- US-41: Com a administrador, vull donar d'alta noves sales indicant el nom, la capacitat i l'equipament des de `/admin/sales` per tal d'ampliar l'oferta d'espais d'estudi.
#### Iteració 2
- US-42: Com a administrador, vull modificar les dades d'una sala existent i activar-la o desactivar-la per tal de mantenir actualitzat el catàleg sense perdre l'historial de reserves.
- US-43: Com a administrador, vull consultar un panell d'estadístiques amb l'ocupació per sala i les franges horàries més demandades per tal d'avaluar l'ús dels espais.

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
        +string penalitzat_fins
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
- `penalitzat_fins` de l'usuari és una data `AAAA-MM-DD` o buida; mentre no ha passat, l'estudiant només pot tenir 1 reserva activa.

### 3.2 Diagrama de seqüència (sequenceDiagram)
Crear una reserva (RF-20 a RF-26, RF-30 a RF-32, RF-34, RF-36, RF-37).
```mermaid
sequenceDiagram
    actor E as Estudiant
    participant N as Navegador
    participant R as Blueprint reserves
    participant BD as Base de dades

    E->>N: omple sala, data, hora d'inici i hora de fi
    N->>R: POST /reserves/nova
    R->>R: valida camps, hores, horari, data i antelació
    R->>BD: SELECT sala per id
    BD-->>R: sala (o cap)
    R->>BD: SELECT reserves actives de la sala i de l'estudiant aquell dia
    BD-->>R: reserves trobades
    R->>BD: SELECT penalitzat_fins i nombre de reserves actives de l'estudiant
    BD-->>R: dades de l'estudiant
    alt alguna condició d'error es compleix
        R-->>N: formulari amb el primer missatge d'error
        N-->>E: mostra l'error
    else totes les condicions són correctes
        R->>BD: INSERT reserva amb estat 'activa'
        BD-->>R: id de la nova reserva
        R-->>N: redirecció a /reserves
        N->>R: GET /reserves
        R-->>N: llista de reserves
        N-->>E: mostra "Reserva creada correctament"
    end
```

### 3.3 Diagrama d'estats (stateDiagram-v2)
Cicle de vida d'una reserva (RF-20, RF-28, RF-33, RF-35).
```mermaid
stateDiagram-v2
    [*] --> activa : l'estudiant crea la reserva i passa totes les validacions (RF-20)
    activa --> cancel·lada : l'estudiant la cancel·la amb 1 hora o més d'antelació (RF-28)
    activa --> cancel·lada : l'estudiant la cancel·la amb menys d'1 hora d'antelació / penalitzat_fins = avui + 7 dies (RF-35)
    activa --> completada : l'hora de fi ja ha passat quan es demana /reserves (RF-33)
    cancel·lada --> [*]
    completada --> [*]
```
notes del diagrama:
- només les reserves `activa` ocupen la sala i compten per als límits de reserves actives i de solapament.
- `cancel·lada` i `completada` són estats finals: una reserva no pot tornar a `activa`.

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

### Alexandre, iteració 1 (v1.0)
- RF-20 : El sistema UniSales ha de proveir a l'estudiant la capacitat de crear una reserva des de `/reserves/nova` indicant la sala, la data, l'hora d'inici i l'hora de fi, i ha de guardar-la amb estat `activa` i redirigir-lo a `/reserves` amb el missatge `Reserva creada correctament`.
- RF-21 : Si la sala, la data, l'hora d'inici o l'hora de fi de la reserva estan buides, el sistema UniSales ha de mostrar el missatge `Error: tots els camps són obligatoris` i no ha de crear cap reserva.
- RF-22 : Si l'hora de fi no és posterior a l'hora d'inici, el sistema UniSales ha de mostrar el missatge `Error: l'hora de fi ha de ser posterior a l'hora d'inici` i no ha de crear cap reserva.
- RF-23 : Si l'hora d'inici és anterior a les 8 o l'hora de fi és posterior a les 21, el sistema UniSales ha de mostrar el missatge `Error: l'horari de reserva és de 8 a 21` i no ha de crear cap reserva.
- RF-24 : Si la data i l'hora d'inici de la reserva ja han passat, el sistema UniSales ha de mostrar el missatge `Error: no es pot reservar en una data passada` i no ha de crear cap reserva.
- RF-25 : Si la sala no existeix o no està activa, el sistema UniSales ha de mostrar el missatge `Error: la sala no està disponible` i no ha de crear cap reserva.
- RF-26 : Si la sala ja té una reserva `activa` el mateix dia que se solapa amb la franja demanada (una comença abans que acabi l'altra), el sistema UniSales ha de mostrar el missatge `Error: la sala ja està reservada en aquesta franja` i no ha de crear cap reserva.
- RF-27 : El sistema UniSales ha de proveir a l'estudiant la capacitat de veure a `/reserves` la llista de les seves reserves, ordenada per data i hora d'inici, amb la sala, la data, la franja horària i l'estat de cada una.
- RF-28 : El sistema UniSales ha de proveir a l'estudiant la capacitat de cancel·lar una reserva seva amb estat `activa` des de `/reserves/<id>/cancelar`, i ha de canviar-ne l'estat a `cancel·lada` i redirigir-lo a `/reserves` amb el missatge `Reserva cancel·lada correctament`.
- RF-29 : Si un estudiant intenta cancel·lar una reserva que no és seva, el sistema UniSales ha de respondre amb el codi 403 i el missatge `Accés no permès` i no ha de modificar la reserva.

### Alexandre, iteració 2 (v2.0)
- RF-30 : Si la reserva dura més de 2 hores, el sistema UniSales ha de mostrar el missatge `Error: una reserva no pot durar més de 2 hores` i no ha de crear cap reserva.
- RF-31 : Si l'estudiant ja té 3 reserves amb estat `activa`, el sistema UniSales ha de mostrar el missatge `Error: ja tens el màxim de reserves actives` i no ha de crear cap reserva.
- RF-32 : Si la data de la reserva és més de 14 dies posterior a la data d'avui, el sistema UniSales ha de mostrar el missatge `Error: només es pot reservar amb 14 dies d'antelació com a màxim` i no ha de crear cap reserva.
- RF-33 : Quan l'estudiant demana `/reserves`, el sistema UniSales ha de canviar a `completada` l'estat de les seves reserves `activa` la data i l'hora de fi de les quals ja han passat.
- RF-34 : Si l'estudiant ja té una reserva `activa`, en qualsevol sala, que se solapa amb la franja demanada, el sistema UniSales ha de mostrar el missatge `Error: ja tens una reserva en aquesta franja` i no ha de crear cap reserva.
- RF-35 : Si un estudiant cancel·la una reserva quan falta menys d'una hora per a l'hora d'inici, el sistema UniSales ha de cancel·lar-la, ha de guardar a `penalitzat_fins` de l'estudiant la data d'avui més 7 dies i ha de mostrar el missatge `Reserva cancel·lada. Penalització: durant 7 dies només pots tenir 1 reserva activa`.
- RF-36 : Si l'estudiant té `penalitzat_fins` igual o posterior a la data d'avui i ja té 1 reserva amb estat `activa`, el sistema UniSales ha de mostrar el missatge `Error: estàs penalitzat i només pots tenir 1 reserva activa` i no ha de crear cap reserva.
- RF-37 : El sistema UniSales ha de comprovar les condicions d'error de la creació d'una reserva en l'ordre dels requisits (RF-21 a RF-26, RF-30 a RF-32, RF-34 i RF-36) i ha de mostrar només el primer error trobat.

### Alex: administració i estadístiques
#### Iteració 1 (v1.0)
- RF-40 : El sistema UniSales ha d'aplicar un full d'estils propi (`app/static/style.css`) enllaçat des de `app/templates/base.html` a totes les vistes de l'aplicació.
- RF-41 : El sistema UniSales ha de mostrar a la capçalera de `base.html` un menú de navegació adaptat al rol i a l'estat de sessió: sense sessió mostra els enllaços a `/login` i `/registre`; amb rol `estudiant` mostra el nom de l'usuari, `/sales`, `/reserves` i `/logout`; i amb rol `admin` mostra a més l'enllaç a `/admin/`.
- RF-42 : El sistema UniSales ha de proveir a l'administrador la capacitat de veure a `/admin/sales` el llistat de totes les sales (actives i inactives) i donar d'alta una sala nova indicant el nom, la capacitat i els equipaments disponibles, guardant-la com a activa i mostrant el missatge `Sala creada correctament`.
- RF-43 : Si el nom o la capacitat de la nova sala estan buits, o si la capacitat no és un enter positiu, el sistema UniSales ha de mostrar el missatge `Error: el nom és obligatori i la capacitat ha de ser un enter positiu` i no ha de crear cap sala.
- RF-44 : Si ja existeix una sala amb el mateix nom, el sistema UniSales ha de mostrar el missatge `Error: ja existeix una sala amb aquest nom` i no ha de crear cap sala.

#### Iteració 2 (v2.0)
- RF-45 : El sistema UniSales ha de proveir a l'administrador la capacitat de modificar el nom, la capacitat i els equipaments d'una sala existent des de `/admin/sales/<id>/editar`, aplicant les mateixes validacions de RF-43 i RF-44 i mostrant el missatge `Sala actualitzada correctament`.
- RF-46 : El sistema UniSales ha de proveir a l'administrador la capacitat d'activar o desactivar una sala existent des de `/admin/sales/<id>/estat` sense esborrar les reserves associades, mostrant el missatge `Estat de la sala actualitzat`.
- RF-47 : El sistema UniSales ha de proveir a l'administrador la capacitat de consultar a `/admin/estadistiques` un panell amb el total de reserves no cancel·lades (`activa` o `completada`) per cada sala i el recompte de reserves per franja horària (`hora_inici`), ordenat de més a menys demanda.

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

### Alexandre, iteració 1 (v1.0)
En tots els escenaris d'aquest bloc la data i l'hora actuals estan fixades.

- GS-20: Reserva correcta (RF-20)
  Atès que avui és 2026-03-10 a les 9:00
  i la sala A101 està activa i no té cap reserva
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 10 i hora de fi 12
  aleshores el sistema crea la reserva amb estat `activa`
  i la redirigeix a `/reserves` amb el missatge `Reserva creada correctament`.

- GS-21: Reserva amb camps buits (RF-21)
  Atès que l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 10 i l'hora de fi buida
  aleshores el sistema mostra `Error: tots els camps són obligatoris`
  i no es crea cap reserva.

- GS-22: Hora de fi no posterior a l'inici (RF-22)
  Atès que l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 12 i hora de fi 12
  aleshores el sistema mostra `Error: l'hora de fi ha de ser posterior a l'hora d'inici`
  i no es crea cap reserva.

- GS-23: Reserva fora d'horari (RF-23)
  Atès que l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 20 i hora de fi 22
  aleshores el sistema mostra `Error: l'horari de reserva és de 8 a 21`
  i no es crea cap reserva.

- GS-24: Reserva en una data passada (RF-24)
  Atès que avui és 2026-03-10 a les 9:00
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-09, hora d'inici 10 i hora de fi 11
  aleshores el sistema mostra `Error: no es pot reservar en una data passada`
  i no es crea cap reserva.

- GS-25: Reserva d'una sala inactiva (RF-25)
  Atès que la sala A102 té `activa` igual a 0
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A102, data 2026-03-11, hora d'inici 10 i hora de fi 11
  aleshores el sistema mostra `Error: la sala no està disponible`
  i no es crea cap reserva.

- GS-26: Sala ja reservada en la franja (RF-26)
  Atès que l'estudiant Pau té una reserva `activa` de la sala A101 el 2026-03-11 de 10 a 12
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 11 i hora de fi 13
  aleshores el sistema mostra `Error: la sala ja està reservada en aquesta franja`
  i no es crea cap reserva.

- GS-27: Franges seguides no se solapen (RF-20, RF-26)
  Atès que l'estudiant Pau té una reserva `activa` de la sala A101 el 2026-03-11 de 10 a 12
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 12 i hora de fi 13
  aleshores el sistema crea la reserva
  i mostra `Reserva creada correctament`.

- GS-28: Llistat de les meves reserves (RF-27)
  Atès que l'estudiant Anna té una reserva de B201 el 2026-03-12 de 9 a 10 i una d'A101 el 2026-03-11 de 16 a 17
  i l'estudiant Pau té una reserva d'A101 el 2026-03-11 de 10 a 11
  i Anna té la sessió iniciada
  quan demana `/reserves`
  aleshores el sistema mostra primer la reserva d'A101 del 2026-03-11 i després la de B201 del 2026-03-12
  i no mostra la reserva de Pau.

- GS-29: Cancel·lar una reserva pròpia (RF-28)
  Atès que avui és 2026-03-10 a les 9:00
  i l'estudiant Anna té una reserva `activa` d'A101 el 2026-03-11 de 10 a 12
  i té la sessió iniciada
  quan cancel·la aquesta reserva des de `/reserves/<id>/cancelar`
  aleshores l'estat de la reserva passa a `cancel·lada`
  i el sistema la redirigeix a `/reserves` amb el missatge `Reserva cancel·lada correctament`.

- GS-30: Cancel·lar una reserva d'un altre (RF-29)
  Atès que l'estudiant Pau té una reserva `activa` d'A101 el 2026-03-11 de 10 a 12
  i l'estudiant Anna té la sessió iniciada
  quan Anna demana cancel·lar la reserva de Pau
  aleshores el sistema respon amb el codi 403 i mostra `Accés no permès`
  i la reserva de Pau continua `activa`.

### Alexandre, iteració 2 (v2.0)
- GS-31: Reserva de més de 2 hores (RF-30)
  Atès que l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-11, hora d'inici 10 i hora de fi 13
  aleshores el sistema mostra `Error: una reserva no pot durar més de 2 hores`
  i no es crea cap reserva.

- GS-32: Màxim de reserves actives (RF-31)
  Atès que l'estudiant Anna té 3 reserves amb estat `activa`
  i té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb una franja lliure
  aleshores el sistema mostra `Error: ja tens el màxim de reserves actives`
  i continua tenint 3 reserves actives.

- GS-33: Reserva amb massa antelació (RF-32)
  Atès que avui és 2026-03-10
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-25, hora d'inici 10 i hora de fi 11
  aleshores el sistema mostra `Error: només es pot reservar amb 14 dies d'antelació com a màxim`
  i no es crea cap reserva.

- GS-34: Reserves passades es completen (RF-33)
  Atès que avui és 2026-03-10 a les 12:00
  i l'estudiant Anna té una reserva `activa` d'A101 el 2026-03-10 de 9 a 11 i una de B201 el 2026-03-10 de 13 a 14
  i té la sessió iniciada
  quan demana `/reserves`
  aleshores la reserva de 9 a 11 apareix amb estat `completada`
  i la de 13 a 14 continua `activa`.

- GS-35: Dues reserves a la mateixa hora en sales diferents (RF-34)
  Atès que l'estudiant Anna té una reserva `activa` d'A101 el 2026-03-11 de 10 a 12
  i té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala B201, data 2026-03-11, hora d'inici 11 i hora de fi 12
  aleshores el sistema mostra `Error: ja tens una reserva en aquesta franja`
  i no es crea cap reserva.

- GS-36: Cancel·lació amb menys d'una hora (RF-35)
  Atès que avui és 2026-03-10 a les 10:30
  i l'estudiant Anna té una reserva `activa` d'A101 el 2026-03-10 d'11 a 12
  i té la sessió iniciada
  quan cancel·la aquesta reserva
  aleshores l'estat de la reserva passa a `cancel·lada`
  i `penalitzat_fins` d'Anna és 2026-03-17
  i el sistema mostra `Reserva cancel·lada. Penalització: durant 7 dies només pots tenir 1 reserva activa`.

- GS-37: Estudiant penalitzat amb una reserva activa (RF-36)
  Atès que avui és 2026-03-10
  i l'estudiant Anna té `penalitzat_fins` igual a 2026-03-15 i 1 reserva `activa`
  i té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb una franja lliure
  aleshores el sistema mostra `Error: estàs penalitzat i només pots tenir 1 reserva activa`
  i no es crea cap reserva.

- GS-38: Penalització acabada (RF-36)
  Atès que avui és 2026-03-10
  i l'estudiant Anna té `penalitzat_fins` igual a 2026-03-09 i 1 reserva `activa`
  i té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb una franja lliure
  aleshores el sistema crea la reserva
  i mostra `Reserva creada correctament`.

- GS-39: Només es mostra el primer error (RF-37)
  Atès que avui és 2026-03-10 a les 9:00
  i l'estudiant Anna té la sessió iniciada
  quan envia el formulari de `/reserves/nova` amb sala A101, data 2026-03-09, hora d'inici 12 i hora de fi 10
  aleshores el sistema mostra `Error: l'hora de fi ha de ser posterior a l'hora d'inici`
  i no mostra `Error: no es pot reservar en una data passada`.

### Alex: administració i estadístiques
#### Iteració 1 (v1.0)
- GS-40: Menú de navegació segons sessió i rol (RF-40, RF-41)
  Atès que l'aplicació carrega la plantilla base amb el full d'estils `style.css`
  quan un visitant sense sessió demana `/login`
  aleshores el menú mostra els enllaços a `/login` i `/registre` i no mostra `/admin/`
  i quan un estudiant inicia sessió el menú mostra `/sales`, `/reserves` i `/logout` i no mostra `/admin/`
  i quan l'administrador inicia sessió el menú mostra també `/admin/`.

- GS-41: Alta de sala correcta (RF-42)
  Atès que l'usuari `admin@unisales.cat` té la sessió iniciada
  quan envia el formulari de `/admin/sales` amb nom `C301`, capacitat `8` i equipaments `pissarra` i `projector`
  aleshores el sistema crea la sala `C301` activa amb aquests equipaments
  i mostra el missatge `Sala creada correctament`.

- GS-42: Alta de sala amb dades no vàlides (RF-43)
  Atès que l'usuari `admin@unisales.cat` té la sessió iniciada
  quan envia el formulari de `/admin/sales` amb nom buit o capacitat `0`
  aleshores el sistema mostra `Error: el nom és obligatori i la capacitat ha de ser un enter positiu`
  i no es crea cap sala nova.

- GS-43: Alta de sala amb nom repetit (RF-44)
  Atès que ja existeix la sala `A101`
  i l'usuari `admin@unisales.cat` té la sessió iniciada
  quan envia el formulari de `/admin/sales` amb nom `A101` i capacitat `6`
  aleshores el sistema mostra `Error: ja existeix una sala amb aquest nom`
  i no es crea cap sala nova.

#### Iteració 2 (v2.0)
- GS-44: Modificació d'una sala existent (RF-45)
  Atès que existeix la sala `A101` amb capacitat `4`
  i l'usuari `admin@unisales.cat` té la sessió iniciada
  quan envia el formulari de `/admin/sales/<id>/editar` amb nom `A101-Renovada`, capacitat `12` i equipament `projector`
  aleshores la sala queda actualitzada amb les noves dades
  i el sistema mostra `Sala actualitzada correctament`.

- GS-45: Desactivació i reactivació d'una sala (RF-46)
  Atès que la sala `A101` té `activa` igual a 1
  i l'usuari `admin@unisales.cat` té la sessió iniciada
  quan envia una petició POST a `/admin/sales/<id>/estat`
  aleshores `activa` passa a 0 i el sistema mostra `Estat de la sala actualitzat`
  i si torna a enviar POST a `/admin/sales/<id>/estat` aleshores `activa` torna a 1.

- GS-46: Panell d'estadístiques d'ocupació i franges (RF-47)
  Atès que hi ha reserves `activa` o `completada` registrades en diferents sales i franges horàries (i alguna `cancel·lada` que no ha de comptar)
  i l'usuari `admin@unisales.cat` té la sessió iniciada
  quan demana `/admin/estadistiques`
  aleshores el sistema mostra el recompte de reserves vàlides per sala i les franges horàries ordenades per nombre de reserves.

## 6. Històric de versions
| Versió | Iteració | Contingut incorporat |
|--------|----------|----------------------|
| v1.0   | 1        | Luka: US-01 a US-04, RF-01 a RF-15, RNF-01, RNF-02, GS-01 a GS-14. Base de dades, registre, sessió, rol admin i llistat de sales. |
| v2.0   | 2        | Luka: US-05, RF-16 a RF-19, GS-15 a GS-19. Filtres de sales. |
| v1.0   | 1        | Alexandre: US-20 a US-23, RF-20 a RF-29, GS-20 a GS-30. Crear, llistar i cancel·lar reserves amb validacions i control de solapaments. |
| v2.0   | 2        | Alexandre: US-24 a US-28, RF-30 a RF-37, GS-31 a GS-39. Normes d'ús: durada màxima, màxim de reserves actives, antelació màxima, reserves completades, solapaments del mateix estudiant i penalització per cancel·lació tardana (camp `penalitzat_fins` al model). |
| v1.0   | 1        | Alex: US-40, US-41, RF-40 a RF-44, GS-40 a GS-43. Acabat visual (`style.css`), menú de navegació per rol i alta de sales des de `/admin/sales`. |
| v2.0   | 2        | Alex: US-42, US-43, RF-45 a RF-47, GS-44 a GS-46. Edició i activació/desactivació de sales i panell d'estadístiques d'ocupació i franges. |

## 7. Traçabilitat requisits → escenaris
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
| RF-20 | GS-20, GS-27 |
| RF-21 | GS-21 |
| RF-22 | GS-22 |
| RF-23 | GS-23 |
| RF-24 | GS-24 |
| RF-25 | GS-25 |
| RF-26 | GS-26, GS-27 |
| RF-27 | GS-28 |
| RF-28 | GS-29 |
| RF-29 | GS-30 |
| RF-30 | GS-31 |
| RF-31 | GS-32 |
| RF-32 | GS-33 |
| RF-33 | GS-34 |
| RF-34 | GS-35 |
| RF-35 | GS-36 |
| RF-36 | GS-37, GS-38 |
| RF-37 | GS-39 |
| RF-40, RF-41 | GS-40 |
| RF-42 | GS-41 |
| RF-43 | GS-42 |
| RF-44 | GS-43 |
| RF-45 | GS-44 |
| RF-46 | GS-45 |
| RF-47 | GS-46 |