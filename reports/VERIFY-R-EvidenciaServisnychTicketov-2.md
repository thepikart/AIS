# VERIFY_CHANGE – validation report č. 2 (R-EvidenciaServisnychTicketov)

Mode: VERIFY_CHANGE, spec baseline 0.1.0, architektonický baseline B-01, approved contract `servisne-tickety` 0.1.0.
Report nemení specification, contract, code, tests ani rozhodnutia. Nadväzuje na `reports/VERIFY-R-EvidenciaServisnychTicketov.md` (zostáva nezmenený ako história).
Dočasné skripty a mutačné kópie boli v scratchpade mimo repozitára; `git status` pred a po overení je zhodný, `__pycache__` nevznikli (spúšťané s `python -B`).

**Výsledky: PASS 41 · FAIL 2 · UNKNOWN 9 · N/A 4.**

## Čo sa zmenilo od reportu č. 1 (zistené `find -newer`)

Zmenené súbory: `lifecycles.yaml` (obnovené `id: LC-DO-UdrzbovaPoziadavka`), `traceability.yaml` (väzby na ADR-003/004, contract, lifecycle a testy), `approval.yaml` (`approved_on`), `deployment.yaml` (not applicable, `confirmed_by_role`), `technology-context.yaml` (`confirmed_by_role`), `reuse-catalog.yaml` (explicitne prázdny), `actors-processes.yaml` (výnimky procesov), nový `tests/test_uloziste.py`. Views, requirements, stories, components, data-objects a interactions sa nezmenili.
Uzavreté nálezy z reportu č. 1: I3 (chýbajúce LC ID), T6 (traceability), P6 (slabý test BR-005), S2/H4 (reuse-catalog, deployment).

## 1. Syntax a schema

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| S1 | YAML v `spec/` | PASS | PyYAML: 0 chýb, 0 prázdnych súborov |
| S2 | Cesty v `manifest.yaml` | PASS | 0 chýbajúcich |
| S3 | Python syntax | PASS | `ast.parse(feature_version=(3,12))` všetkých súborov `src/`, `tests/` |
| S4 | Štruktúra OpenAPI | PASS | 13 `$ref` sa rozrieši, 4 unikátne lowerCamelCase operationId, cesty kebab-case plural |
| S5 | Formálna validácia voči OpenAPI 3.1 meta-schéme | UNKNOWN | validátor nie je k dispozícii (bez tretích strán); nahradené S4 a C2 |

## 2. IDs

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| I1 | IDs v approved contracte (38) | PASS | všetky v spec; `LC-DO-UdrzbovaPoziadavka` je opäť v `lifecycles.yaml` |
| I2 | IDs v mapping.yaml (41) | PASS | 0 chýbajúcich |
| I3 | IDs v `traceability.yaml`; súbory `tests/…` existujú | PASS | 0 chýbajúcich IDs, 0 chýbajúcich súborov |
| I4 | SC v testoch ↔ `.feature` | PASS | 17/17 |

## 3. Traceability

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| T1 | Requirement → SC | PASS | 17/17 riadkov v `traceability.yaml`; `acceptance_scenarios` = SC v `.feature` |
| T2 | BR → SC | PASS | `business-rules.yaml` zhodné s tagmi `@BR-…` (súbory nezmenené od reportu č. 1) |
| T3 | US → SC | PASS | US-001 6 + US-002 11 = 17 (nezmenené) |
| T4 | Contract operácia ↔ mapping | PASS | scenarios, role, AS a HTTP metóda/cesta zhodné pre všetky 4 operácie |
| T5 | SC → test | PASS | 17/17 `test_SC_NNN` v `tests/test_akceptacia.py`; 34/34 testov OK |
| T6 | Register obsahuje ADR-003/004, contract, lifecycle, testy | PASS | `traceability.yaml`: INT-001/002→ADR-003, R→ADR-004, R→LC, INT/AS→`servisne-tickety`, contract→`tests/test_contract.py`, SC-001→`test_akceptacia.py`, BR-003→`test_domena.py`, BR-005→`test_uloziste.py`, AC-UdrzbaAServis→`test_hranice.py`; všetkých 5 testovacích súborov je v registri. Poznámka: väzba SC→test je jedným riadkom (SC-001 s popisom „SC-001 až SC-017"), jednotlivé scenáre sa spárujú podľa názvov testov; `src/` v registri nie je (spec to nepožaduje) |

## 4. Service Realization, Application Usage, procesy

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| A1 | Requirement ↔ obe Application Services | PASS | `requirements.yaml.realized_by`; REQ view (obrázok sa od overenia nezmenil) |
| A2 | AS Serving BP; BP Realization BS | PASS | architecture-context (SR view); obrázky nezmenené od overenia v tejto session |
| A3 | Application Usage AS-ServisneTickety ↔ AI-RecepcneRozhranie | UNKNOWN | AU view tento vzťah nezobrazuje; základom je ADR-003 |
| A4 | BS-ServisAUdrzbaIzieb ↔ AS-ServisneTickety | PASS | ADR-003 „iba odvodene"; `service-realization.yaml` a traceability zhodné |
| A5 | `actors-processes.yaml` zodpovedá scenárom | PASS | výnimky BP-ZaevidovaniePoziadavky (chýba údaj SC-002, nedostupnosť SC-011) a BP-VykonanieUdrzby (neplatný prechod SC-004/015, súbeh SC-012) |

## 5. Component boundaries

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| B1 | AC-UdrzbaAServis bez závislosti na iných komponentoch | PASS | `components.yaml`: `allowed_dependencies: []`; `tests/test_hranice.py` OK |
| B2 | Dáta vlastní AC-UdrzbaAServis | PASS | `data-objects.yaml`; entita je v `src/udrzba_a_servis/domena.py`; DO-StavIzby sa nemení |
| B3 | Smer AC-HotelovaAplikacia → AC-UdrzbaAServis | UNKNOWN | `components.yaml` AC-HotelovaAplikacia nedefinuje; smer podporuje iba architecture-context (SC view, v tejto session neotvorený) |
| B4 | Iba štandardná knižnica (ADR-004) | PASS | `test_iba_standardna_kniznica` |
| B5 | Rozhranie volá iba aplikačné API komponentu | PASS | `test_hotelova_aplikacia_pouziva_iba_aplikacne_api_udrzby` |

## 6. Zhoda code s approved contractom

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| C1 | Operácie, cesty, metódy, operationId | PASS | `test_operacie_a_kody_zodpovedaju_approved_contractu` číta approved contract |
| C2 | Dokumentované kódy a tvar odpovedí | PASS | 20 (operácia, kód) párov vyvolaných testom; nezávislý skript: 19 odpovedí validovaných voči schémam contractu, 0 odchýlok, správne content-type |
| C3 | Autorizácia per operácia | PASS | testy 401/403 pre každú operáciu; neznáma rola 403 (ADR-004) |
| C4 | Poradie kontrol 401→403→400→404→409 | PASS | `test_poradie_kontrol` |
| C5 | Čas RFC 3339 UTC | PASS | regex v testoch aj skripte |
| C6 | Správanie mimo contractu | UNKNOWN | neznáma cesta 404 a iná metóda 405 (problem-details) nad rámec contractu; `HEAD` vracia `501 text/html`; `X-Role` s medzerami sa akceptuje (200); `Content-Type` požiadavky sa nekontroluje; výnimka mimo ošetrených chýb (500) nie je ošetrená. Contract ani profil to nerozhodujú |
| C7 | Contract je interne konzistentný | **FAIL** | approved `servisne-tickety.openapi.yaml` ř. 189 (`IdTicketu`) a ř. 243 (`ServisnyTicket.idTicketu`): „pozri otvorený bod O1… (DO identifikátor neobsahuje)". `data-objects.yaml` už `idTicketu` obsahuje, tvrdenie v contracte je neplatné a odkazuje na report. Contract som nemenil |

## 7. Lifecycle, scenarios a invariants

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| L1 | `lifecycles.yaml` ↔ kód | PASS | prechody Nahlasena→Prijata→Vykonavana→Vyriesena a počiatočný stav sú zhodné s `PRECHODY` v `domena.py` |
| P1 | SC-001..017 testované a prechádzajú | PASS | `python -B -m unittest discover -s tests`: 34 testov OK |
| P2 | BR-001, BR-002 | PASS | SC-001,005,007,009,014; mutácie M2, M7 zachytené |
| P3 | BR-003 | PASS | SC-010, `test_historia_sa_neda_upravit_zvonka`; M3 zachytená |
| P4 | BR-004 | PASS | SC-008; M5 zachytená |
| P5 | BR-005 – správanie | PASS | SC-012 (8 súbežných pokusov: jeden 201, ostatné 409) |
| P6 | BR-005 – atomicita | PASS | nový `test_zmena_stavu_je_atomicka`; mutácia M4 (bez zámku) je teraz zachytená (v reporte č. 1 prežila) |
| P7 | Lifecycle (všetky neplatné prechody) | PASS | `test_kazdy_nepovoleny_prechod_je_zamietnuty_a_nic_nezmeni`; M1 zachytená |
| P8 | QR-001 | PASS | SC-011, SC-016, 503 pre všetky operácie; M8 (503 odstránené) zachytená; kód nemá retry ani idempotency key |
| P9 | QR-002 | PASS | SC-005, 009, 017; M6 zachytená |
| P10 | Negatívne prípady mimo `.feature` | PASS | 404, neplatné telo, extra polia, prázdna rola |

Mutačné kontroly na kópii mimo repozitára: M1–M8 všetky **KILLED**.

## 8. Technológia a nasadenie

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| H1 | Python 3.12 alebo novší | UNKNOWN | `py -0`: dostupný iba 3.14.7; syntax kompatibilná s 3.12 (S3) |
| H2 | Úložisko in-memory za portom (ADR-004) | PASS | `uloziste.py` |
| H3 | PostgreSQL / ART-HotelDb | N/A | ADR-004: mimo rozsahu |
| H4 | Deployable Artifact | N/A | `deployment.yaml`: `not applicable`, `confirmed_by_role: Adriana`; ADR-004 |
| H5 | GAP Analysis | N/A | `gap-analysis.md`: NOT YET PERFORMED; Requirement je approved a nezávisí od gapu (AGENTS §6) |
| H6 | Reuse catalog | N/A | `reuse-catalog.yaml`: „nepreberá sa žiadny ABB ani SBB" (potvrdzujúce pole, ako pri deployment.yaml, tam nie je) |

## 9. ADR, approval a otvorené otázky

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| D1 | ADR-002, 003, 004 | PASS | `Status: Accepted` |
| D2 | `approval.yaml` zhodný s contractom | PASS | contract_id, version 0.1.0 = `info.version`, spec 0.1.0, `approved_on: 2026-11-22`, `unresolved_decisions: []` |
| D3 | Pull request schválenia | UNKNOWN | `approved_in_pull_request: null` |
| D4 | Approved contract sa po schválení nezmenil | UNKNOWN | súbory sú untracked v git, žiadny hash; mtime contractu (10:11:57) je skôr než `approval.yaml` (10:55), čo nie je dôkaz |
| D5 | Business význam potvrdený človekom | UNKNOWN | BR-001..005 a lifecycle nemajú `status` ani `confirmed_by_role`; DoD IMPLEMENT_CHANGE vyžaduje potvrdenie |
| D6 | Otvorené otázky v modeli | UNKNOWN | architecture-context: R-EvidenciaServisnychTicketov realizuje Principle, nie Goal („potvrdiť zámer"); hranica voči R-PrepojenieAktualizacieUlohMedziOddeleniami a R-RealTimeAktualizaciaUloh |
| D7 | Pracovné dokumenty sú aktuálne | **FAIL** | `spec/drafts/DRAFT-R-EvidenciaServisnychTicketov.md` ř. 60 (`open_questions: DEC-2..DEC-5`) a `reports/DESIGN-CONTRACT-R-EvidenciaServisnychTicketov.md` ř. 50 (`O1..O7`), ř. 55 (O1) uvádzajú ako otvorené body, ktoré uzavreli ADR-003/004, profil a Data Object. Nejde o autoritatívne vstupy |

## 10. Súhrn

- **FAIL (2):** C7 (popisy v approved contracte odkazujú na uzavretý bod O1 a tvrdia, že DO nemá identifikátor), D7 (zastarané pracovné dokumenty).
- **UNKNOWN (9):** S5, A3, B3, C6, H1, D3, D4, D5, D6.
- **N/A (4):** H3, H4, H5, H6.
