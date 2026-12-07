// Kafejnīcas „Pupiņa” saskarnes darbības: ēdienkarte, pasūtīšana un statusa pārbaude.
"use strict";

// Kategoriju secība un virsraksti ēdienkartē.
const KATEGORIJAS = [
  { kods: "dzēriens", virsraksts: "Dzērieni" },
  { kods: "ēdiens", virsraksts: "Ēdieni" },
  { kods: "deserts", virsraksts: "Deserti" },
];

const saraksts = document.getElementById("edienu-saraksts");
const forma = document.getElementById("pasutijuma-forma");
const klientaLauks = document.getElementById("klients");
const kopsummasTeksts = document.getElementById("kopsumma");
const pasutijumaZinojums = document.getElementById("pasutijuma-zinojums");
const statusaForma = document.getElementById("statusa-forma");
const numuraLauks = document.getElementById("pasutijuma-nr");
const statusaRezultats = document.getElementById("statusa-rezultats");

// Centus pārvērš tekstā formātā „12,34 €”.
function formatetCenu(centi) {
  return (centi / 100).toFixed(2).replace(".", ",") + " €";
}

// Izveido HTML elementu ar klasi un tekstu (tekstu ieliek droši, ar textContent).
function elements(tags, klase, teksts) {
  const el = document.createElement(tags);
  if (klase) el.className = klase;
  if (teksts !== undefined) el.textContent = teksts;
  return el;
}

// Parāda ziņojumu zem pasūtījuma formas; kļūdas – sarkanā krāsā.
function raditZinojumu(teksts, irKluda) {
  pasutijumaZinojums.textContent = teksts;
  pasutijumaZinojums.classList.toggle("kluda", irKluda);
  pasutijumaZinojums.classList.toggle("veiksme", !irKluda && teksts !== "");
}

// Visi daudzuma lauki ēdienkartē.
function daudzumaLauki() {
  return Array.from(saraksts.querySelectorAll("input.daudzums"));
}

// Nolasa daudzumu no lauka; tukšs lauks = 0.
function nolasitDaudzumu(lauks) {
  return lauks.value.trim() === "" ? 0 : Number(lauks.value);
}

// Pārrēķina „Kopā: …” pēc ievadītajiem daudzumiem.
function atjaunotKopsummu() {
  let kopa = 0;
  for (const lauks of daudzumaLauki()) {
    const daudzums = nolasitDaudzumu(lauks);
    if (Number.isFinite(daudzums) && daudzums > 0) {
      kopa += Math.round(daudzums * Number(lauks.dataset.cena));
    }
  }
  kopsummasTeksts.textContent = formatetCenu(kopa);
}

// Lapa ielādējas → GET /api/edieni → ēdienkarti sagrupē pa kategorijām.
async function ieladetEdienkarti() {
  try {
    const atbilde = await fetch("/api/edieni");
    if (!atbilde.ok) throw new Error("statuss " + atbilde.status);
    const edieni = await atbilde.json();
    zimetEdienkarti(edieni);
  } catch (e) {
    saraksts.replaceChildren(elements("p", "zinojums kluda", "Neizdevās ielādēt ēdienkarti. Mēģini pārlādēt lapu."));
  }
}

function zimetEdienkarti(edieni) {
  saraksts.replaceChildren();
  // Zināmās kategorijas noteiktā secībā, tad citas (ja tādas parādās).
  const kodi = KATEGORIJAS.map((k) => k.kods);
  const citas = [...new Set(edieni.map((e) => e.kategorija))].filter((k) => !kodi.includes(k));
  const grupas = KATEGORIJAS.concat(citas.map((k) => ({ kods: k, virsraksts: k })));

  for (const grupa of grupas) {
    const grupasEdieni = edieni.filter((e) => e.kategorija === grupa.kods);
    if (grupasEdieni.length === 0) continue;

    const bloks = elements("div", "kategorija");
    bloks.appendChild(elements("h3", "kategorijas-virsraksts", grupa.virsraksts));
    for (const ediens of grupasEdieni) {
      const rinda = elements("div", "ediens");
      const laukaId = "daudzums-" + ediens.id;

      const nosaukums = elements("label", "ediena-nosaukums", ediens.nosaukums);
      nosaukums.htmlFor = laukaId;
      const cena = elements("span", "ediena-cena", formatetCenu(ediens.cena_centi));

      const lauks = elements("input", "daudzums");
      lauks.type = "number";
      lauks.id = laukaId;
      lauks.min = "0";
      lauks.max = "10";
      lauks.step = "1";
      lauks.value = "0";
      lauks.inputMode = "numeric";
      lauks.dataset.id = ediens.id;
      lauks.dataset.cena = ediens.cena_centi;
      lauks.setAttribute("aria-label", "Daudzums: " + ediens.nosaukums);
      lauks.addEventListener("input", atjaunotKopsummu);

      rinda.append(nosaukums, cena, lauks);
      bloks.appendChild(rinda);
    }
    saraksts.appendChild(bloks);
  }
  atjaunotKopsummu();
}

// Nospiež „Pasūtīt” → POST /api/pasutijumi ar ēdieniem, kuru daudzums > 0.
async function pasutit(notikums) {
  notikums.preventDefault();
  raditZinojumu("", false);

  const rindas = [];
  for (const lauks of daudzumaLauki()) {
    const daudzums = nolasitDaudzumu(lauks);
    if (daudzums !== 0) {
      rindas.push({ ediena_id: Number(lauks.dataset.id), daudzums: daudzums });
    }
  }
  const dati = { klients: klientaLauks.value, rindas: rindas };

  const poga = forma.querySelector("button[type=submit]");
  poga.disabled = true;
  try {
    const atbilde = await fetch("/api/pasutijumi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(dati),
    });
    const json = await atbilde.json();
    if (atbilde.status === 201) {
      forma.reset();
      for (const lauks of daudzumaLauki()) lauks.value = "0";
      atjaunotKopsummu();
      raditZinojumu(
        "Pasūtījums Nr. " + json.id + " pieņemts. Kopā " + formatetCenu(json.kopsumma_centi) + ".",
        false
      );
    } else {
      raditZinojumu(json.kluda || "Pasūtījumu neizdevās izveidot.", true);
    }
  } catch (e) {
    raditZinojumu("Neizdevās sazināties ar serveri. Mēģini vēlreiz.", true);
  } finally {
    poga.disabled = false;
  }
}

// Nospiež „Pārbaudīt” → GET /api/pasutijumi/<id> → parāda statusu un rindas.
async function parbauditStatusu(notikums) {
  notikums.preventDefault();
  const numurs = numuraLauks.value.trim();
  statusaRezultats.replaceChildren();

  if (!/^\d+$/.test(numurs)) {
    statusaRezultats.appendChild(elements("p", "zinojums kluda", "Ievadi pasūtījuma numuru."));
    return;
  }

  try {
    const atbilde = await fetch("/api/pasutijumi/" + numurs);
    if (atbilde.status === 404) {
      statusaRezultats.appendChild(elements("p", "zinojums kluda", "Pasūtījums nav atrasts"));
      return;
    }
    const p = await atbilde.json();
    if (!atbilde.ok) {
      statusaRezultats.appendChild(elements("p", "zinojums kluda", p.kluda || "Kļūda, pārbaudot statusu."));
      return;
    }
    zimetStatusu(p);
  } catch (e) {
    statusaRezultats.appendChild(elements("p", "zinojums kluda", "Neizdevās sazināties ar serveri. Mēģini vēlreiz."));
  }
}

function zimetStatusu(p) {
  const virsraksts = elements("p", "statusa-virsraksts");
  virsraksts.append("Pasūtījums Nr. " + p.id + " (" + p.klients + "): ");
  virsraksts.appendChild(elements("strong", "statuss-" + p.statuss, p.statuss));

  const saraksts = elements("ul", "statusa-rindas");
  for (const r of p.rindas) {
    saraksts.appendChild(
      elements("li", null, r.nosaukums + " × " + r.daudzums + " — " + formatetCenu(r.daudzums * r.cena_centi))
    );
  }
  const kopa = elements("p", "kopa", "Kopā: " + formatetCenu(p.kopsumma_centi));
  statusaRezultats.append(virsraksts, saraksts, kopa);
}

forma.addEventListener("submit", pasutit);
statusaForma.addEventListener("submit", parbauditStatusu);
ieladetEdienkarti();
