CREATE TABLE IF NOT EXISTS usuari (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    contrasenya_hash TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'estudiant' CHECK (rol IN ('estudiant', 'admin')),
    data_alta TEXT NOT NULL DEFAULT (datetime('now')),
    penalitzat_fins TEXT
);

CREATE TABLE IF NOT EXISTS sala (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL UNIQUE,
    capacitat INTEGER NOT NULL,
    activa INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS equipament (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS sala_equipament (
    sala_id INTEGER NOT NULL,
    equipament_id INTEGER NOT NULL,
    PRIMARY KEY (sala_id, equipament_id),
    FOREIGN KEY (sala_id) REFERENCES sala (id) ON DELETE CASCADE,
    FOREIGN KEY (equipament_id) REFERENCES equipament (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS reserva (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuari_id INTEGER NOT NULL,
    sala_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    hora_inici INTEGER NOT NULL,
    hora_fi INTEGER NOT NULL,
    estat TEXT NOT NULL DEFAULT 'activa' CHECK (estat IN ('activa', 'cancel·lada', 'completada')),
    creada_el TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (usuari_id) REFERENCES usuari (id),
    FOREIGN KEY (sala_id) REFERENCES sala (id)
);
