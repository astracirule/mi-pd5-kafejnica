# Kafejnīca „Pupiņa”: pasūtījumu lietotne

Vienkārša tīmekļa lietotne kafejnīcai: klients telefonā redz ēdienkarti, pasūta un pēc
pasūtījuma numura pārbauda, vai pasūtījums ir gatavs. Barista maina statusu ar REST API.

Izveidots kursa „Mākslīgā intelekta pamati” PD5 darbā: kodu rakstīja MI aģents, students
vadīja darbu un pārbaudīja rezultātu ar testiem, `git diff` un pārlūku.

## Uzstādīšana

Vajag Python 3 un Git.

```bash
git clone <repozitorija adrese>
cd mi-pd5-kafejnica
python -m pip install -r requirements.txt
```

Windows datorā `python` vietā var būt jāraksta `py`. Ja macOS vai Linux rāda kļūdu
„externally-managed-environment”, izveido virtuālo vidi:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Palaišana

```bash
python app.py
```

Pārlūkā atver <http://127.0.0.1:5000>. Serveri aptur ar `Ctrl+C`.

Pirmajā palaišanā tiek izveidots fails `kafejnica.db` no `shema.sql` un `sakuma_dati.sql`.
Lai atgrieztos pie sākuma datiem, aptur serveri un izdzēs `kafejnica.db`.

## Testi

```bash
python testi.py            # visi 26 testi
python testi.py db         # datu bāzes shēma (7)
python testi.py sql        # SQL vaicājumi (3)
python testi.py api        # REST API (13)
python testi.py ui         # saskarnes faili (3)
```

SQL vaicājumu izpilde ar sākuma datiem (datubāze tiek veidota atmiņā, `kafejnica.db` netiek mainīts):

```bash
python palaist_sql.py vaicajumi/v1.sql
python palaist_sql.py "SELECT nosaukums, cena_centi FROM edieni"
```

## Failu struktūra

| Fails | Slānis | Kas tajā ir |
|---|---|---|
| `static/index.html` | Saskarne | Lapas saturs: ēdienkarte, pasūtījuma forma, statusa pārbaude |
| `static/style.css` | Saskarne | Lapas izskats (kafejnīcas krāsas, šaurā ekrāna izkārtojums) |
| `static/app.js` | Saskarne | Darbības pārlūkā: ielādē ēdienkarti, sūta pasūtījumu, pārbauda statusu (`fetch`) |
| `app.py` | Serveris, REST API | Flask serveris: pārbauda pieprasījumus un strādā ar datubāzi |
| `shema.sql` | Datu bāze | Tabulu `edieni`, `pasutijumi`, `pasutijuma_rindas` struktūra un ierobežojumi |
| `sakuma_dati.sql` | Datu bāze | Sākuma dati: 8 ēdieni, 5 pasūtījumi, 10 rindas |
| `vaicajumi/v1.sql`–`v3.sql` | Datu bāze | SQL vaicājumi: ēdienkarte, pasūtījumu kopsummas, populārākie ēdieni |
| `prasibas.md` | – | Lietotnes prasības un precizējumi P1–P4 |
| `AGENTS.md` | – | Pastāvīgi noteikumi MI aģentam |
| `testi.py` | – | 26 pieņemšanas testi |
| `palaist_sql.py` | – | Palīgrīks SQL vaicājumu izpildei |
| `uzvednes.md` | – | Atkārtoti izmantojamas uzvedņu veidnes darbam ar MI aģentu |
| `requirements.txt` | – | Vajadzīgās Python bibliotēkas (Flask) |

## REST API

Visi dati ir JSON formātā. Kļūdas gadījumā atbilde ir `{"kluda": "<paskaidrojums>"}`.

| Metode un adrese | Ko dara | Statusa kodi |
|---|---|---|
| `GET /api/edieni` | Atgriež pieejamo ēdienu sarakstu (`id`, `nosaukums`, `kategorija`, `cena_centi`), kārtotu pēc kategorijas un cenas | `200` |
| `POST /api/pasutijumi` | Izveido pasūtījumu, piemēram, `{"klients": "Marta", "rindas": [{"ediena_id": 2, "daudzums": 2}]}` | `201`, `400` |
| `GET /api/pasutijumi/<id>` | Atgriež pasūtījumu ar statusu, rindām un kopsummu | `200`, `404` |
| `PATCH /api/pasutijumi/<id>` | Maina statusu, piemēram, `{"statuss": "gatavo"}` | `200`, `400`, `404` |

Noteikumi (precizējumi no `prasibas.md`):

- **P1** Statuss mainās tikai par vienu soli uz priekšu: `jauns` → `gatavo` → `gatavs` → `izsniegts`.
- **P2** Ja viens ēdiens norādīts vairākās rindās, tās apvieno; kopējam daudzumam jābūt 1–10.
- **P3** Ēdienkartē rāda tikai pieejamos ēdienus.
- **P4** Ja kaut viena rinda ir kļūdaina, neko nesaglabā.

Statusa kodi: `200` izdevās, `201` izveidots jauns ieraksts, `400` nederīgi dati, `404` nav atrasts.
