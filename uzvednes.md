# Uzvedņu veidnes darbam ar MI aģentu

Atkārtoti izmantojamas uzvednes. Aizstāj laukus `<...>` ar savām vērtībām.
Pirms katras veidnes, ja aģents pats nelasa `AGENTS.md`, pieraksti: „Izlasi AGENTS.md un ievēro tā noteikumus.”

---

## 1. Plāns pirms koda

Lieto plāna vai jautājumu režīmā, pirms aģents sāk rakstīt kodu.

```text
Izlasi <prasību fails> sadaļas <sadaļu nosaukumi>. NERAKSTI KODU un nemaini failus.
Uzraksti plānu uzdevumam: <uzdevuma apraksts>.
1) Kurus failus izveidosi vai mainīsi: <gaidāmie faili>. Citus failus nemaini.
2) Kādas funkcijas vai daļas būs katrā failā un ko katra dara.
3) Kādas pārbaudes veiksi un ko atgriezīsi katrā gadījumā (piemēram, statusa kodi <kodi>).
4) Kā tiks ievēroti precizējumi <precizējumu saraksts, piemēram, P1–P4>.
5) Ar kuru komandu pārbaudīsi rezultātu: <testa komanda>.
Beigās uzdod līdz <skaits> jautājumiem par to, kas prasībās nav skaidrs.
```

Pēc atbildes: salīdzini plānu ar prasībām. Ja kaut kas trūkst, lūdz papildināt un tikai tad ļauj rakstīt kodu.

---

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

Lieto darba (Agent) režīmā pēc tam, kad plāns apstiprināts.

```text
Plāns apstiprināts. Izveido <funkcionalitāte> pēc plāna.
Drīkst mainīt tikai: <atļautie faili vai mapes>.
Nemaini: <aizliegtie faili, piemēram, testi.py, sakuma_dati.sql, AGENTS.md>.
Ja bez cita faila maiņas nevar, vispirms paskaidro, kāpēc, un gaidi atļauju.
Tehnoloģijas: <tehnoloģijas>. Neinstalē citas bibliotēkas.
Kad pabeidz, palaid: <testa komanda>. Ja tests neizdodas, labo <koda fails>, nevis testus.
Beigās uzraksti:
- kurus failus mainīji;
- kura pārbaude kodā atbilst kuram testam;
- kā es to varu pārbaudīt pats (komanda vai adrese pārlūkā: <adrese>).
```

Pēc atbildes pārbaudi pats: `git status`, `git diff --stat`, `<testa komanda>` un, ja vajag, pārlūkā.

---

## 3. Precīza izmaiņa vienā failā

Lieto nelielām izmaiņām, kur skaidri zināms, kurš fails jāmaina.

```text
Maini TIKAI failu <fails>.
Prasība: <precīzs izmaiņas apraksts, piemēram, krāsas, izmēri, teksts>.
Nemaini <citi faili, piemēram, HTML, JavaScript> un <ko nedrīkst pārsaukt, piemēram, klašu nosaukumus>.
Pēc izmaiņas parādi, kuras rindas mainīji, un palaid: <testa komanda>.
```

Pēc atbildes: `git diff --stat` jārāda tikai `<fails>`. Pārbaudi rezultātu (piemēram, pārlūkā ar `Ctrl+F5`) un tikai tad izveido commit.
