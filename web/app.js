"use strict";
// Webové rozhranie nad approved contractmi (ADR-013). O oprávnení rozhoduje backend; tu sa iba nezobrazuje,
// čo zvolená rola nesmie. Bez automatického retry a periodického obnovovania (QR-001, QR-005).

const RECEPCNY = "ACT-Recepcny", UDRZBA = "ACT-PracovnikUdrzby", MANAZER = "ROLE-HotelovyManazer",
  UCTOVNIK = "ROLE-UctovnikFinancnyPracovnik", DEVOPS = "ROLE-DevOpsCloudInzinier";

const ROLY = { [RECEPCNY]: "Recepčný", [UDRZBA]: "Pracovník údržby", [MANAZER]: "Hotelový manažér",
  [UCTOVNIK]: "Účtovník / finančný pracovník", [DEVOPS]: "DevOps / Cloud inžinier" };

const TEXTY = { Nahlasena: "Nahlásená", Prijata: "Prijatá", Vykonavana: "Vykonávaná", Vyriesena: "Vyriešená",
  Pripravena: "Pripravená", VUdrzbe: "V údržbe", NaUpratanie: "Na upratanie", Rezervovana: "Rezervovaná", Ubytovana: "Ubytovaná",
  Odhlasena: "Odhlásená", Koncept: "Koncept", Aktivny: "Aktívny", Nesparovana: "Nespárovaná",
  Sparovana: "Spárovaná", Automaticke: "automaticky", Rucne: "ručne", Neodoslana: "Neodoslaná",
  Odmietnuta: "Odmietnutá", Otvoreny: "Otvorený", Vyrieseny: "Vyriešený", automaticky: "automaticky",
  rucne: "ručne", HotelovaAplikacia: "Hotelová aplikácia", IntegracnaBrana: "Integračná brána" };

const obsah = document.getElementById("obsah");
const sprava = document.getElementById("sprava");
let rola = RECEPCNY;

// ---------- pomocníci ----------
function el(znacka, vlastnosti = {}, ...deti) {
  const prvok = document.createElement(znacka);
  for (const [k, v] of Object.entries(vlastnosti)) {
    if (k.startsWith("on")) prvok.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) prvok.setAttribute(k, v === true ? "" : v);
  }
  prvok.append(...deti.flat().filter(d => d !== null && d !== undefined && d !== false));
  return prvok;
}
const t = kod => TEXTY[kod] ?? kod ?? "–";
const cas = iso => iso ? new Date(iso).toLocaleString("sk-SK") : "–";
const eur = suma => Number(suma).toLocaleString("sk-SK", { style: "currency", currency: "EUR" });
const kto = kod => ROLY[kod] ?? kod ?? "–";
const enc = encodeURIComponent;

const FARBY = { Pripravena: "ok", Vyriesena: "ok", Vyrieseny: "ok", Aktivny: "ok", Sparovana: "ok", Prijata: "ok",
  Odmietnuta: "zle", Otvoreny: "zle", VUdrzbe: "pozor", NaUpratanie: "pozor", Nahlasena: "pozor", Nesparovana: "pozor", Vykonavana: "",
  Ubytovana: "", Rezervovana: "", Koncept: "sivy", Odhlasena: "sivy", Neodoslana: "sivy" };
// "Prijata" je pri tickete rozpracovaný stav, pri e-faktúre konečný.
const stitok = (kod, farba = FARBY[kod], text = t(kod)) => el("span", { class: "stitok " + (farba ?? "") }, text);
const prazdne = text => el("p", { class: "prazdne" }, text);

function den(posun = 0) {
  const d = new Date(Date.now() + posun * 86400000);
  return d.toLocaleDateString("sv-SE");   // miestny dátum v tvare RRRR-MM-DD
}

let casovac;

function oznam(text, chyba = false) {
  clearTimeout(casovac);
  sprava.textContent = text;
  sprava.className = chyba ? "chyba" : "";
  sprava.hidden = !text;
  if (text && !chyba) casovac = setTimeout(() => oznam(""), 6000);   // chyba ostáva, kým ju používateľ nezavrie
}
sprava.addEventListener("click", () => oznam(""));

async function api(metoda, cesta, telo) {
  const volby = { method: metoda, headers: { "X-Role": rola } };
  if (telo !== undefined) {
    volby.headers["Content-Type"] = "application/json";
    volby.body = JSON.stringify(telo);
  }
  let odpoved;
  try {
    odpoved = await fetch("/api" + cesta, volby);
  } catch {
    throw new Error("Služba je dočasne nedostupná; zopakujte akciu.");
  }
  const json = (odpoved.headers.get("Content-Type") || "").includes("json");
  const data = json ? await odpoved.json() : null;
  if (!odpoved.ok) {
    throw new Error(data?.detail ? `${data.title}: ${data.detail}` : "Služba je dočasne nedostupná; zopakujte akciu.");
  }
  return data;
}

async function skus(akcia) {
  try {
    await akcia();
  } catch (e) {
    oznam(e.message, true);
  }
}

// Vykoná zmenu, znova načíta obrazovku a zobrazí výsledok.
function zmena(akcia, text) {
  return skus(async () => {
    oznam("");
    const vysledok = await akcia();
    await zobraz();
    oznam(typeof text === "function" ? text(vysledok) : text);
  });
}

const tlacidlo = (text, klik, vedlajsie) => el("button", { type: "button",
  class: vedlajsie === "nebezpecne" ? "vedlajsie nebezpecne" : vedlajsie ? "vedlajsie" : null, onclick: klik }, text);

function tabulka(hlavicky, riadky) {
  if (!riadky.length) return prazdne("Žiadne záznamy.");
  return el("div", { class: "tabulka karty" }, el("table", {},
    el("thead", {}, el("tr", {}, hlavicky.map(h => el("th", {}, h)))),
    el("tbody", {}, riadky.map(r => el("tr", {}, r.map((b, i) => el("td", { "data-label": hlavicky[i], class: typeof b === "string" && b.length <= 22 ? "cele" : null }, el("div", {}, b))))))));
}

const pole = (popis, vlastnosti) => el("label", {}, popis, el("input", vlastnosti));

function vyber(popis, meno, moznosti) {
  return el("label", {}, popis, el("select", { name: meno },
    moznosti.map(([hodnota, text]) => el("option", { value: hodnota }, text))));
}

function formular(nadpis, polia, textTlacidla, odoslat) {
  return el("form", { class: "karta", onsubmit: e => {
    e.preventDefault();
    odoslat(Object.fromEntries(new FormData(e.target)), e.target);
  } }, el("h3", {}, nadpis), el("div", { class: "riadok" }, polia, el("button", {}, textTlacidla)));
}

const karta = (nadpis, ...deti) => el("section", {}, el("h3", {}, nadpis), deti);

// Pri zamietnutom vstupe ostane formulár na obrazovke, aby ho bolo možné opraviť.
async function nacitaj(cesta) {
  try {
    return await api("GET", cesta);
  } catch (e) {
    oznam(e.message, true);
    return null;
  }
}

// ---------- UI-01, UI-02: servisné tickety ----------
async function servisneTickety() {
  const tickety = await api("GET", "/servisne-tickety");
  const dalsi = { Nahlasena: "Prijata", Prijata: "Vykonavana", Vykonavana: "Vyriesena" };
  return [
    rola === RECEPCNY && formular("Nahlásiť požiadavku",
      [pole("Číslo izby", { name: "cisloIzby", required: true }), pole("Popis", { name: "popis", required: true, size: 40 })],
      "Nahlásiť", d => zmena(() => api("POST", "/servisne-tickety", d), "Ticket bol nahlásený.")),
    karta("Zoznam ticketov", tabulka(["Izba", "Popis", "Stav", "Nahlásené", "História", ""], tickety.map(k => [
      k.cisloIzby, k.popis, stitok(k.stav, k.stav === "Prijata" ? "" : FARBY[k.stav]), cas(k.vytvoreneKedy),
      el("details", {}, el("summary", {}, "Zobraziť"), k.historiaStavov.map(z =>
        el("div", {}, `${t(z.doStavu)} – ${kto(z.kym)}, ${cas(z.kedy)}`))),
      rola === UDRZBA && dalsi[k.stav] && tlacidlo(t(dalsi[k.stav]) + " →", () => zmena(
        () => api("POST", `/servisne-tickety/${enc(k.idTicketu)}/zmeny-stavu`, { cielovyStav: dalsi[k.stav] }),
        "Stav ticketu bol zmenený."))
    ])))
  ];
}

// ---------- UI-03: stavy izieb ----------
const STAVY_IZBY = ["Pripravena", "NaUpratanie", "VUdrzbe"];

async function stavyIzieb() {
  const izby = await api("GET", "/stavy-izieb");
  const zaznamenat = (cislo, stav) => zmena(
    () => api("POST", `/stavy-izieb/${enc(cislo)}/zmeny-stavu`, { cielovyStav: stav }), "Stav izby bol zaznamenaný.");
  return [
    rola === UDRZBA && formular("Zaznamenať stav izby",
      [pole("Číslo izby", { name: "cisloIzby", required: true }),
        vyber("Stav", "stav", STAVY_IZBY.map(s => [s, t(s)]))],
      "Zaznamenať", d => zaznamenat(d.cisloIzby, d.stav)),
    karta("Izby so zaznamenaným stavom a obsadené izby (ostatné sú pripravené a voľné)",
      izby.length ? el("div", { class: "dlazdice" }, izby.map(i =>
        el("div", { class: "dlazdica" + (i.stav !== "Pripravena" ? " udrzba" : "") },
          el("b", {}, i.cisloIzby),
          el("div", { class: "riadok" }, i.obsadena && stitok("Ubytovana", "", "Obsadená"), stitok(i.stav)),
          i.zmenil && el("small", {}, `${kto(i.zmenil)}, ${cas(i.zmeneneKedy)}`),
          rola === UDRZBA && el("div", { class: "riadok" }, STAVY_IZBY.filter(s => s !== i.stav)
            .map(s => tlacidlo(t(s) + " →", () => zaznamenat(i.cisloIzby, s), true))))
      )) : prazdne("Žiadne záznamy."))
  ];
}

// ---------- UI-04: kalendár obsadenosti ----------
const obdobie = { od: den(-3), do: den(10) };

async function kalendar() {
  const k = await nacitaj(`/obsadenosti-izieb?od=${enc(obdobie.od)}&do=${enc(obdobie.do)}`);
  const detail = el("div");
  const priznaky = d => [d.rezervovana && "rez.", d.obsadena && "obs.", d.blokovana && "blok."].filter(Boolean);
  const zapis = (id, druh, text) => zmena(
    () => api("POST", `/rezervacie/${enc(id)}/${druh}`), text);
  const otvor = (izba, datum) => skus(async () => {
    const d = await api("GET", `/obsadenosti-izieb/${enc(izba)}/dni/${enc(datum)}`);
    oznam("");
    queueMicrotask(() => detail.scrollIntoView({ behavior: "smooth", block: "nearest" }));
    detail.replaceChildren(karta(`Izba ${d.cisloIzby}, ${d.datum}: ${priznaky(d).join(", ") || "voľná"}`,
      tabulka(["Rezervácia", "Od", "Do", "Stav", ""], d.rezervacie.map(r => [r.idRezervacie, r.od, r.do, stitok(r.stav),
        r.stav === "Rezervovana" && tlacidlo("Check-in", () => zapis(r.idRezervacie, "zapisy-check-inu", "Check-in bol zapísaný.")) ||
        r.stav === "Ubytovana" && tlacidlo("Check-out", () => zapis(r.idRezervacie, "zapisy-check-outu", "Check-out bol zapísaný."))
      ]))));
  });
  const prvaIzba = k?.izby[0]?.dni ?? [];
  return [
    formular("Obdobie",
      [pole("Od", { type: "date", name: "od", value: obdobie.od, required: true }),
        pole("Do", { type: "date", name: "do", value: obdobie.do, required: true })],
      "Zobraziť", d => { Object.assign(obdobie, d); obnov(); }),
    k && karta("Obsadenosť",
      el("p", { class: "legenda" }, [["rezervovana", "rez. = rezervovaná"], ["obsadena", "obs. = obsadená"], ["blokovana", "blok. = blokovaná"]]
        .map(([trieda, text]) => el("span", {}, el("i", { class: trieda }), text)), el("span", {}, "Kliknutím na deň zobrazíte detail.")),
      el("div", { class: "tabulka" }, el("table", { class: "kalendar" },
        el("thead", {}, el("tr", {}, el("th", {}, "Izba"), prvaIzba.map(d => el("th", { class: d.datum === den() ? "dnes" : null }, d.datum.slice(8) + "." + d.datum.slice(5, 7) + ".")))),
        el("tbody", {}, k.izby.map(i => el("tr", {}, el("th", {}, i.cisloIzby), i.dni.map(d => el("td", {},
          el("button", { type: "button", "aria-label": `Izba ${i.cisloIzby}, ${d.datum}`,
            class: d.blokovana ? "blokovana" : d.obsadena ? "obsadena" : d.rezervovana ? "rezervovana" : "",
            onclick: () => otvor(i.cisloIzby, d.datum) }, priznaky(d).join(" ") || "·"))))))))),
    detail
  ];
}

// ---------- UI-05: vyhľadávanie rezervácií ----------
const kriteria = {};

async function vyhladavanie() {
  const parametre = new URLSearchParams(Object.entries(kriteria).filter(([, v]) => v));
  const najdene = parametre.size ? await nacitaj("/rezervacie?" + parametre) : null;   // BR-021
  const text = (popis, meno, typ = "text") => pole(popis, { name: meno, type: typ, value: kriteria[meno] ?? "" });
  const stav = vyber("Stav", "stav", [["", "všetky"], ["Rezervovana", t("Rezervovana")], ["Ubytovana", t("Ubytovana")], ["Odhlasena", t("Odhlasena")]]);
  stav.querySelector("select").value = kriteria.stav ?? "";
  return [
    formular("Kritériá", [text("Rezervácia", "idRezervacie"), text("Izba", "cisloIzby"), text("Od", "od", "date"),
      text("Do", "do", "date"), stav, text("Meno hosťa", "menoHosta")],
      "Vyhľadať", d => { Object.assign(kriteria, d); obnov(); }),
    !parametre.size && el("p", { class: "prazdne" }, "Zadajte aspoň jedno kritérium (napríklad izbu 101)."),
    najdene && karta("Rezervácie", tabulka(["Rezervácia", "Hosť", "Izba", "Od", "Do", "Stav"],
      najdene.rezervacie.map(r => [r.idRezervacie, r.menoHosta, r.cisloIzby, r.od, r.do, stitok(r.stav)])))
  ];
}

// ---------- UI-06: cenníky ----------
function formularCennika(cennik) {
  const riadky = el("div");
  const pridaj = (polozka = {}) => {
    const riadok = el("div", { class: "riadok" },
      pole("Typ izby", { class: "typ", required: true, value: polozka.typIzby ?? "" }),
      pole("Cena za noc (EUR)", { class: "cena", type: "number", step: "0.01", required: true, value: polozka.cenaZaNoc ?? "" }),
      tlacidlo("Odobrať", () => riadok.remove(), true));
    riadky.append(riadok);
  };
  (cennik?.polozky ?? [{}]).forEach(pridaj);
  return el("form", { class: "karta", onsubmit: e => {
    e.preventDefault();
    const d = new FormData(e.target);
    const telo = { nazov: d.get("nazov"), od: d.get("od"), do: d.get("do"),
      polozky: [...riadky.children].map(r => ({ typIzby: r.querySelector(".typ").value, cenaZaNoc: Number(r.querySelector(".cena").value) })) };
    zmena(() => cennik ? api("PUT", `/cenniky/${enc(cennik.idCennika)}`, telo) : api("POST", "/cenniky", telo), "Cenník bol uložený.");
  } },
    el("h3", {}, cennik ? `Upraviť: ${cennik.nazov}` : "Nový cenník"),
    el("div", { class: "riadok" },
      pole("Názov", { name: "nazov", required: true, value: cennik?.nazov ?? "" }),
      pole("Od", { name: "od", type: "date", required: true, value: cennik?.od ?? "" }),
      pole("Do", { name: "do", type: "date", required: true, value: cennik?.do ?? "" })),
    riadky,
    el("p", { class: "riadok" }, tlacidlo("Pridať tarifu", () => pridaj(), true), el("button", {}, "Uložiť")));
}

async function cenniky() {
  const { cenniky: zoznam } = await api("GET", "/cenniky");
  const miesto = el("div", {}, rola === MANAZER && formularCennika());
  const akcie = c => rola === MANAZER && el("div", { class: "riadok" },
    c.stav === "Koncept" ? [
      tlacidlo("Upraviť", () => { miesto.replaceChildren(formularCennika(c)); miesto.scrollIntoView(); }, true),
      tlacidlo("Aktivovať", () => zmena(() => api("POST", `/cenniky/${enc(c.idCennika)}/aktivacie`), "Cenník bol aktivovaný.")),
      tlacidlo("Zmazať", () => confirm(`Zmazať cenník „${c.nazov}“?`) &&
        zmena(() => api("DELETE", `/cenniky/${enc(c.idCennika)}`), "Cenník bol zmazaný."), "nebezpecne")
    ] : tlacidlo("Deaktivovať", () => zmena(() => api("POST", `/cenniky/${enc(c.idCennika)}/deaktivacie`), "Cenník bol deaktivovaný."), true));
  return [
    karta("Cenníky", tabulka(["Názov", "Platnosť", "Tarify", "Stav", "Zmenené", ""], zoznam.map(c => [
      c.nazov, `${c.od} – ${c.do}`, c.polozky.map(p => el("div", {}, `${p.typIzby}: ${eur(p.cenaZaNoc)}`)),
      stitok(c.stav), cas(c.zmeneneKedy), akcie(c)
    ]))),
    miesto
  ];
}

// ---------- UI-07, UI-08: faktúry a e-faktúry ----------
async function faktury() {
  const { faktury: zoznam } = await api("GET", "/faktury");
  const detail = el("div");
  const otvor = cislo => skus(async () => {
    const f = await api("GET", `/faktury/${enc(cislo)}`);
    let odoslanie = null, chybaOdoslania = null;
    try {
      odoslanie = await api("GET", `/faktury/${enc(cislo)}/odoslania`);
    } catch (e) {
      chybaOdoslania = e.message;
    }
    oznam("");
    queueMicrotask(() => detail.scrollIntoView({ behavior: "smooth", block: "nearest" }));
    detail.replaceChildren(karta(`Faktúra ${f.cisloFaktury}`,
      el("p", {}, `${f.menoHosta}, izba ${f.izba}, ${f.od} – ${f.do}, rezervácia ${f.idRezervacie}. Vystavená ${cas(f.vystaveneKedy)}.`),
      tabulka(["Položka", "Množstvo", "Jednotková cena", "Suma"], [
        ...f.polozkyUbytovania.map(p => [`Ubytovanie – ${p.typIzby}`, `${p.pocetNoci} noci`, eur(p.cenaZaNoc), eur(p.suma)]),
        ...f.polozkySpotreby.map(p => [p.nazovPolozky, p.mnozstvo, eur(p.jednotkovaCena), eur(p.suma)])]),
      el("p", {}, el("strong", {}, `Spolu: ${eur(f.sumaSpolu)}`)),
      el("p", {}, odoslanie ? `E-faktúra: ${t(odoslanie.stavOdoslania)}${odoslanie.odoslaneKedy ? ", " + cas(odoslanie.odoslaneKedy) : ""}` +
        (odoslanie.dovodOdmietnutia ? ` (${odoslanie.dovodOdmietnutia})` : "") : chybaOdoslania),
      odoslanie && odoslanie.stavOdoslania !== "Prijata" && tlacidlo("Odoslať na štátny portál", () => skus(async () => {
        await api("POST", `/faktury/${enc(cislo)}/odoslania`);
        await otvor(cislo);
        oznam("E-faktúra bola odoslaná (náhrada portálu).");
      }))));
  });
  return [
    formular("Vystaviť faktúru", [pole("ID rezervácie (odhlásená, napr. REZ-0904)", { name: "idRezervacie", required: true, size: 30 })],
      "Vystaviť", d => zmena(() => api("POST", "/faktury", d), f => `Faktúra ${f.cisloFaktury} bola vystavená.`)),
    karta("Faktúry", tabulka(["Číslo", "Hosť", "Rezervácia", "Suma", "Vystavená", ""], zoznam.map(f => [
      f.cisloFaktury, f.menoHosta, f.idRezervacie, eur(f.sumaSpolu), cas(f.vystaveneKedy),
      tlacidlo("Detail", () => otvor(f.cisloFaktury), true)
    ]))),
    detail
  ];
}

// ---------- UI-09: bankové transakcie ----------
async function transakcie() {
  const { transakcie: zoznam } = await api("GET", "/bankove-transakcie");
  const akcie = x => {
    if (x.stav === "Sparovana") {
      return tlacidlo("Zrušiť párovanie", () => zmena(
        () => api("POST", `/bankove-transakcie/${enc(x.idTransakcie)}/zrusenia-parovania`), "Párovanie bolo zrušené."), true);
    }
    const cislo = el("input", { placeholder: "číslo faktúry", size: 12, "aria-label": "Číslo faktúry" });
    return el("div", { class: "riadok" }, cislo, tlacidlo("Spárovať", () => zmena(
      () => api("POST", `/bankove-transakcie/${enc(x.idTransakcie)}/parovania`, { cisloFaktury: cislo.value }),
      "Platba bola spárovaná.")));
  };
  return [
    el("p", {}, tlacidlo("Načítať transakcie z banky (náhrada)", () => zmena(() => api("POST", "/nacitania-transakcii"),
      v => `Nové: ${v.pocetNovych}, spárované: ${v.pocetSparovanych}, preskočené: ${v.pocetPreskocenych}.`))),
    karta("Bankové transakcie", tabulka(["Transakcia", "Dátum", "Suma", "VS", "Platiteľ", "Stav", "Faktúra", ""],
      zoznam.map(x => [x.idTransakcie, x.datum, eur(x.suma), x.variabilnySymbol, x.platitel,
        stitok(x.stav, FARBY[x.stav], t(x.stav) + (x.sposobParovania ? ` (${t(x.sposobParovania)})` : "")), x.cisloFaktury ?? "–", akcie(x)])))
  ];
}

// ---------- UI-10: IT tickety ----------
async function itTickety() {
  const tickety = await api("GET", "/it-tickety");
  return [
    formular("Založiť IT ticket",
      [vyber("Cieľ", "ciel", [["HotelovaAplikacia", t("HotelovaAplikacia")], ["IntegracnaBrana", t("IntegracnaBrana")]]),
        pole("Popis", { name: "popis", required: true, size: 40 })],
      "Založiť", d => zmena(() => api("POST", "/it-tickety", d), "IT ticket bol založený.")),
    karta("IT tickety", tabulka(["Cieľ", "Popis", "Zdroj", "Stav", "Vytvorený", "Vyriešený", ""], tickety.map(k => [
      t(k.ciel), k.popis, t(k.zdroj), stitok(k.stav), `${kto(k.vytvorene.kto)}, ${cas(k.vytvorene.kedy)}`,
      k.vyriesene ? `${kto(k.vyriesene.kto)}, ${cas(k.vyriesene.kedy)}` : "–",
      k.stav === "Otvoreny" && tlacidlo("Vyriešiť", () => zmena(
        () => api("POST", `/it-tickety/${enc(k.idTicketu)}/vyriesenia`), "IT ticket bol vyriešený."))
    ])))
  ];
}

// ---------- navigácia ----------
const IKONY = {
  tickety: "M4 7h16v3a2 2 0 0 0 0 4v3H4v-3a2 2 0 0 0 0-4z",
  izby: "M3 18V7M3 14h18v4M7 11h3M13 14v-3h5a3 3 0 0 1 3 3",
  kalendar: "M4 6h16v14H4zM4 10h16M8 3v5M16 3v5",
  vyhladavanie: "M11 4a7 7 0 1 0 0 14a7 7 0 0 0 0-14M20 20l-4-4",
  cenniky: "M4 12V4h8l8 8l-8 8zM8.5 8.5h.01",
  faktury: "M6 3h12v18l-3-2l-3 2l-3-2l-3 2zM9 8h6M9 12h6",
  banka: "M3 9l9-5l9 5zM5 10v7M10 10v7M14 10v7M19 10v7M3 20h18",
  "it-tickety": "M3 12h4l2-6l4 12l2-6h6"
};

function ikona(kluc) {
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg"), cesta = document.createElementNS(ns, "path");
  for (const [k, v] of Object.entries({ viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": "1.8",
    "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" })) svg.setAttribute(k, v);
  cesta.setAttribute("d", IKONY[kluc]);
  svg.append(cesta);
  return svg;
}
const OBRAZOVKY = {
  tickety: ["Servisné tickety", [RECEPCNY, UDRZBA], servisneTickety],
  izby: ["Stavy izieb", [RECEPCNY, UDRZBA], stavyIzieb],
  kalendar: ["Kalendár obsadenosti", [RECEPCNY], kalendar],
  vyhladavanie: ["Vyhľadávanie rezervácií", [RECEPCNY], vyhladavanie],
  cenniky: ["Cenníky", [MANAZER, UCTOVNIK], cenniky],
  faktury: ["Faktúry", [UCTOVNIK], faktury],
  banka: ["Bankové transakcie", [UCTOVNIK], transakcie],
  "it-tickety": ["IT tickety", [DEVOPS], itTickety]
};

let poradie = 0;   // odpoveď starej obrazovky nesmie prepísať novú

// Adresa: #rola/obrazovka
async function zobraz() {
  const [zRoly, zObrazovky] = location.hash.slice(1).split("/");
  rola = Object.hasOwn(ROLY, zRoly) ? zRoly : RECEPCNY;
  const povolene = Object.entries(OBRAZOVKY).filter(([, o]) => o[1].includes(rola));
  const [kluc, obrazovka] = povolene.find(([k]) => k === zObrazovky) ?? povolene[0];
  document.getElementById("rola").value = rola;
  document.getElementById("menu").replaceChildren(...povolene.map(([k, o]) =>
    el("a", { href: `#${rola}/${k}`, "aria-current": k === kluc ? "page" : null }, ikona(k), o[0])));
  document.querySelector("#menu [aria-current]").scrollIntoView({ block: "nearest", inline: "nearest" });
  document.title = `${obrazovka[0]} – Hotelový systém`;

  const moje = ++poradie;
  const hlava = el("div", { class: "hlava" }, el("h2", {}, obrazovka[0]), tlacidlo("Obnoviť", () => obnov(), true));
  // Pri prechode na inú obrazovku ukáže, že sa načítava; pri obnovení tej istej obsah neblikne.
  if (obsah.dataset.obrazovka !== rola + kluc) obsah.replaceChildren(hlava, el("p", { class: "nacitava" }, "Načítava sa…"));
  obsah.dataset.obrazovka = rola + kluc;
  try {
    const deti = await obrazovka[2]();
    if (moje === poradie) obsah.replaceChildren(hlava, ...deti.filter(Boolean));
  } catch (e) {
    if (moje !== poradie) return;
    obsah.replaceChildren(hlava);
    oznam(e.message, true);
  }
}

function obnov() {
  oznam("");
  return zobraz();
}

document.getElementById("rola").append(...Object.entries(ROLY).map(([k, v]) => el("option", { value: k }, v)));
document.getElementById("rola").addEventListener("change", e => { location.hash = e.target.value; });
window.addEventListener("hashchange", obnov);
obnov();
