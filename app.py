"""Kafejnīcas „Pupiņa” serveris: REST API un statiskās lapas atgriešana.

Palaišana: python app.py, pēc tam pārlūkā http://127.0.0.1:5000
"""
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

MAPE = Path(__file__).resolve().parent
STATIKA = MAPE / "static"

# Statusa secība (P1): katram statusam atļauts tikai viens nākamais solis uz priekšu.
STATUSI = ("jauns", "gatavo", "gatavs", "izsniegts")
NAKAMAIS_STATUSS = {"jauns": "gatavo", "gatavo": "gatavs", "gatavs": "izsniegts"}

MAX_VARDA_GARUMS = 40
MIN_DAUDZUMS = 1
MAX_DAUDZUMS = 10

app = Flask(__name__, static_folder=None)
app.config["KAFEJNICA_DB"] = "kafejnica.db"
app.json.ensure_ascii = False  # garumzīmes JSON atbildēs rāda kā burtus, nevis \u kodus


# ---------- Datu bāze ----------

def db_cels():
    """Datubāzes faila ceļš. Nolasa katru reizi no app.config (tehniskā prasība 2)."""
    cels = Path(app.config["KAFEJNICA_DB"])
    return cels if cels.is_absolute() else MAPE / cels


def savienot():
    """Atver savienojumu ar datubāzi. Ja faila vēl nav, izveido to no shema.sql un sakuma_dati.sql."""
    cels = db_cels()
    jauna = not cels.exists()
    db = sqlite3.connect(cels)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")  # ieslēdz ārējo atslēgu pārbaudi (tehniskā prasība 4)
    if jauna:
        try:
            for fails in ("shema.sql", "sakuma_dati.sql"):
                db.executescript((MAPE / fails).read_text(encoding="utf-8"))
        except Exception:
            db.close()
            cels.unlink(missing_ok=True)  # neatstāj pusizveidotu datubāzi
            raise
    return db


def kluda(teksts, kods):
    """Kļūdas atbilde formātā {"kluda": "..."}."""
    return jsonify({"kluda": teksts}), kods


def pasutijums_vardnica(db, pasutijuma_id):
    """Nolasa vienu pasūtījumu ar rindām un kopsummu. Ja pasūtījuma nav, atgriež None."""
    p = db.execute(
        "SELECT id, klients, statuss, izveidots FROM pasutijumi WHERE id = ?",
        (pasutijuma_id,),
    ).fetchone()
    if p is None:
        return None
    rindas = db.execute(
        "SELECT e.nosaukums, r.daudzums, r.cena_centi "
        "FROM pasutijuma_rindas AS r JOIN edieni AS e ON e.id = r.ediena_id "
        "WHERE r.pasutijuma_id = ? ORDER BY r.id",
        (pasutijuma_id,),
    ).fetchall()
    return {
        "id": p["id"],
        "klients": p["klients"],
        "statuss": p["statuss"],
        "izveidots": p["izveidots"],
        "rindas": [dict(r) for r in rindas],
        # Kopsummu rēķina ar cenu pasūtīšanas brīdī, nevis pašreizējo cenu.
        "kopsumma_centi": sum(r["daudzums"] * r["cena_centi"] for r in rindas),
    }


def ir_vesels_skaitlis(v):
    """True, ja v ir vesels skaitlis (bool un 2.5 neskaitās)."""
    return isinstance(v, int) and not isinstance(v, bool)


# ---------- REST API ----------

@app.get("/api/edieni")
def edienkarte():
    """GET /api/edieni: tikai pieejamie ēdieni (P3), kārtoti pēc kategorijas un cenas."""
    db = savienot()
    try:
        rindas = db.execute(
            "SELECT id, nosaukums, kategorija, cena_centi FROM edieni "
            "WHERE pieejams = 1 ORDER BY kategorija, cena_centi, id"
        ).fetchall()
    finally:
        db.close()
    return jsonify([dict(r) for r in rindas]), 200


@app.post("/api/pasutijumi")
def izveidot_pasutijumu():
    """POST /api/pasutijumi: pārbauda datus un saglabā jaunu pasūtījumu."""
    dati = request.get_json(silent=True)
    if not isinstance(dati, dict):
        return kluda("Pieprasījumam jābūt JSON objektam.", 400)

    # 1. Klienta vārds: nav tukšs (atstarpes neskaitās) un ne garāks par 40 rakstzīmēm.
    klients = dati.get("klients")
    if not isinstance(klients, str) or not klients.strip():
        return kluda("Ievadi klienta vārdu.", 400)
    klients = klients.strip()
    if len(klients) > MAX_VARDA_GARUMS:
        return kluda(f"Klienta vārds nedrīkst būt garāks par {MAX_VARDA_GARUMS} rakstzīmēm.", 400)

    # 2. Rindas: saraksts ar vismaz vienu rindu.
    rindas = dati.get("rindas")
    if not isinstance(rindas, list) or not rindas:
        return kluda("Pasūtījumā jābūt vismaz vienam ēdienam.", 400)

    # 3. Katra rinda: vesels ediena_id un daudzums 1–10. Vienādus ēdienus apvieno (P2).
    daudzumi = {}  # ediena_id -> kopējais daudzums
    for rinda in rindas:
        if not isinstance(rinda, dict):
            return kluda("Katrai rindai jābūt objektam ar ediena_id un daudzums.", 400)
        ediena_id = rinda.get("ediena_id")
        daudzums = rinda.get("daudzums")
        if not ir_vesels_skaitlis(ediena_id):
            return kluda("Nederīgs ēdiena numurs (ediena_id).", 400)
        if not ir_vesels_skaitlis(daudzums) or not MIN_DAUDZUMS <= daudzums <= MAX_DAUDZUMS:
            return kluda(f"Daudzumam jābūt veselam skaitlim no {MIN_DAUDZUMS} līdz {MAX_DAUDZUMS}.", 400)
        daudzumi[ediena_id] = daudzumi.get(ediena_id, 0) + daudzums
    for ediena_id, daudzums in daudzumi.items():
        if daudzums > MAX_DAUDZUMS:
            return kluda(f"Viena ēdiena kopējais daudzums nedrīkst pārsniegt {MAX_DAUDZUMS} (P2).", 400)

    db = savienot()
    try:
        # 4. Katrs ēdiens eksistē un ir pieejams; paņemam pašreizējo cenu.
        cenas = {}
        for ediena_id in daudzumi:
            e = db.execute(
                "SELECT nosaukums, cena_centi, pieejams FROM edieni WHERE id = ?", (ediena_id,)
            ).fetchone()
            if e is None:
                return kluda(f"Ēdiens Nr. {ediena_id} neeksistē.", 400)
            if e["pieejams"] != 1:
                return kluda(f"Ēdiens „{e['nosaukums']}” šobrīd nav pieejams.", 400)
            cenas[ediena_id] = e["cena_centi"]

        # 5. Saglabā pasūtījumu un rindas vienā transakcijā (P4): vai nu viss, vai nekas.
        with db:
            kursors = db.execute(
                "INSERT INTO pasutijumi (klients, statuss) VALUES (?, 'jauns')", (klients,)
            )
            pasutijuma_id = kursors.lastrowid
            for ediena_id, daudzums in daudzumi.items():
                db.execute(
                    "INSERT INTO pasutijuma_rindas (pasutijuma_id, ediena_id, daudzums, cena_centi) "
                    "VALUES (?, ?, ?, ?)",
                    (pasutijuma_id, ediena_id, daudzums, cenas[ediena_id]),
                )
    except sqlite3.IntegrityError:
        return kluda("Datu bāze noraidīja pasūtījumu: nederīgi dati.", 400)
    finally:
        db.close()

    kopsumma = sum(daudzumi[i] * cenas[i] for i in daudzumi)
    return jsonify({
        "id": pasutijuma_id,
        "klients": klients,
        "statuss": "jauns",
        "kopsumma_centi": kopsumma,
    }), 201


@app.get("/api/pasutijumi/<int:pasutijuma_id>")
def nolasit_pasutijumu(pasutijuma_id):
    """GET /api/pasutijumi/<id>: viens pasūtījums ar rindām vai 404."""
    db = savienot()
    try:
        p = pasutijums_vardnica(db, pasutijuma_id)
    finally:
        db.close()
    if p is None:
        return kluda(f"Pasūtījums Nr. {pasutijuma_id} nav atrasts.", 404)
    return jsonify(p), 200


@app.patch("/api/pasutijumi/<int:pasutijuma_id>")
def mainit_statusu(pasutijuma_id):
    """PATCH /api/pasutijumi/<id>: maina statusu tikai par vienu soli uz priekšu (P1)."""
    dati = request.get_json(silent=True)
    db = savienot()
    try:
        rinda = db.execute(
            "SELECT statuss FROM pasutijumi WHERE id = ?", (pasutijuma_id,)
        ).fetchone()
        if rinda is None:
            return kluda(f"Pasūtījums Nr. {pasutijuma_id} nav atrasts.", 404)

        jauns = dati.get("statuss") if isinstance(dati, dict) else None
        if jauns not in STATUSI:
            return kluda(f"Statusam jābūt vienam no: {', '.join(STATUSI)}.", 400)
        pasreizejais = rinda["statuss"]
        if NAKAMAIS_STATUSS.get(pasreizejais) != jauns:
            return kluda(
                f"Statusu „{pasreizejais}” nevar mainīt uz „{jauns}”. "
                "Statuss mainās tikai par vienu soli uz priekšu (P1).",
                400,
            )

        with db:
            db.execute(
                "UPDATE pasutijumi SET statuss = ? WHERE id = ?", (jauns, pasutijuma_id)
            )
        p = pasutijums_vardnica(db, pasutijuma_id)
    finally:
        db.close()
    return jsonify(p), 200


@app.errorhandler(404)
def nav_atrasts(_e):
    return kluda("Šāda adrese nav atrasta.", 404)


@app.errorhandler(405)
def nav_atlauts(_e):
    return kluda("Šai adresei šī HTTP metode nav atļauta.", 405)


# ---------- Statiskie faili (saskarne) ----------

@app.get("/")
def sakumlapa():
    return send_from_directory(STATIKA, "index.html")


@app.get("/style.css")
def stils():
    return send_from_directory(STATIKA, "style.css")


@app.get("/app.js")
def skripts():
    return send_from_directory(STATIKA, "app.js")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
