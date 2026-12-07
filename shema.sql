-- Kafejnīcas „Pupiņa” datu bāzes shēma (SQLite).
-- Izpilda pirms sakuma_dati.sql. Naudas summas glabā centos (veseli skaitļi).

-- Ēdienkarte: katrs ēdiens vai dzēriens, ko var pasūtīt.
CREATE TABLE IF NOT EXISTS edieni (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,             -- unikāls numurs, piešķir automātiski
    nosaukums   TEXT    NOT NULL UNIQUE,                       -- obligāts, nevar atkārtoties
    kategorija  TEXT    NOT NULL
                CHECK (kategorija IN ('dzēriens', 'ēdiens', 'deserts')),  -- tikai trīs vērtības
    cena_centi  INTEGER NOT NULL CHECK (cena_centi > 0),       -- cena centos, lielāka par 0
    pieejams    INTEGER NOT NULL DEFAULT 1
                CHECK (pieejams IN (0, 1))                     -- 1 = var pasūtīt, 0 = nav pieejams
);

-- Pasūtījumi: viens ieraksts katram klienta pasūtījumam.
CREATE TABLE IF NOT EXISTS pasutijumi (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,              -- pasūtījuma numurs
    klients    TEXT    NOT NULL,                               -- klienta vārds
    izveidots  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),  -- pasūtīšanas laiks
    statuss    TEXT    NOT NULL DEFAULT 'jauns'
               CHECK (statuss IN ('jauns', 'gatavo', 'gatavs', 'izsniegts'))  -- tikai četri statusi
);

-- Pasūtījuma rindas: viena rinda = viens ēdiens vienā pasūtījumā.
CREATE TABLE IF NOT EXISTS pasutijuma_rindas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,          -- rindas numurs
    pasutijuma_id  INTEGER NOT NULL REFERENCES pasutijumi(id), -- ārējā atslēga: kuram pasūtījumam rinda pieder
    ediena_id      INTEGER NOT NULL REFERENCES edieni(id),     -- ārējā atslēga: kurš ēdiens pasūtīts
    daudzums       INTEGER NOT NULL CHECK (daudzums BETWEEN 1 AND 10),  -- daudzums no 1 līdz 10
    cena_centi     INTEGER NOT NULL                            -- ēdiena cena pasūtīšanas brīdī
);
