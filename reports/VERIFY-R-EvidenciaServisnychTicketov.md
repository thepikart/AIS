# VERIFY_CHANGE – validation report (R-EvidenciaServisnychTicketov)

Mode: VERIFY_CHANGE, spec baseline 0.1.0, architektonický baseline B-01, approved contract `servisne-tickety` 0.1.0 (`spec/contracts/approved/`).
Report nemení specification, contract, code, tests ani rozhodnutia. Dočasné skripty a kópie pre mutačné kontroly boli v scratchpade mimo repozitára (`…/scratchpad/konformita.py`, `…/scratchpad/mut/`). Jediný zásah: odstránil som `__pycache__`, ktoré vznikli mojím behom testov (`python -I` ignoruje `PYTHONDONTWRITEBYTECODE`); `git status` pred a po overení je zhodný.

Výsledky (S2 sa počíta ako N/A pre `deployment.yaml` a UNKNOWN pre `reuse-catalog.yaml`): **PASS** 36 · **FAIL** 4 (I3, T6, C7, D7) · **UNKNOWN** 11 · **N/A** 4.

## 1. Syntax a schema

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| S1 | YAML v `spec/` sa dá načítať | PASS | PyYAML načítal všetky neprázdne `*.yaml`, 0 chýb |
| S2 | Prázdne registrované súbory | N/A / UNKNOWN | `deployment.yaml`: N/A – ADR-004 „Deployable Artifact sa nevytvára". `reuse-catalog.yaml` je prázdny a spec ho pre túto zmenu neodkazuje, ale potvrdenie rozsahu chýba → **UNKNOWN** |
| S3 | Cesty z `manifest.yaml` existujú | PASS | 0 chýbajúcich ciest |
| S4 | Python syntax `src/`, `tests/` | PASS | `ast.parse` všetkých súborov; aj s `feature_version=(3,12)` |
| S5 | Štruktúra OpenAPI (`$ref`, operationId, cesty) | PASS | 13 `$ref` sa rozrieši; 4 unikátne lowerCamelCase operationId; cesty kebab-case plural (`contract test` + skript) |
| S6 | Formálna validácia voči OpenAPI 3.1 meta-schéme | UNKNOWN | Validátor nie je k dispozícii (tretie strany sa nepridávajú); nahradené vlastnou kontrolou S5 a C2 |

## 2. Existencia IDs

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| I1 | IDs v `servisne-tickety.mapping.yaml` (41) | PASS | všetky nájdené v spec / architecture-context |
| I2 | IDs v `traceability.yaml` | PASS | 0 neexistujúcich |
| I3 | IDs v approved `servisne-tickety.openapi.yaml` (38) | **FAIL** | `LC-DO-UdrzbovaPoziadavka` (`x-lifecycle`, popis schémy `Stav`) v spec neexistuje: `lifecycles.yaml` už nemá `id` a žiadny súbor v `spec/` ho neuvádza. Ostatných 37 IDs existuje |
| I4 | SC použité v testoch existujú | PASS | 17 `test_SC_NNN` ↔ 17 `@SC-NNN` v `.feature` |

## 3. Traceability

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| T1 | Requirement → SC | PASS | `traceability.yaml`: 17/17 SC; `requirements.yaml.acceptance_scenarios` = SC v `.feature` |
| T2 | BR → SC | PASS | pre BR-001..005 sú `scenarios` v `business-rules.yaml` zhodné s tagmi `@BR-…` v `.feature` |
| T3 | US → SC | PASS | US-001 uvádza 6, US-002 11 scenárov (spolu 17) |
| T4 | Contract operácia → SC | PASS | `x-scenarios` = mapping.yaml pre všetky 4 operácie; rovnaké role, AS aj HTTP metóda/cesta |
| T5 | SC → test | PASS | 17/17 scenárov má test v `tests/test_akceptacia.py`; 33/33 testov OK |
| T6 | Záznam v `traceability.yaml` pre ADR-003/004, contract, code, tests | **FAIL** | v registri chýbajú väzby INT-001/INT-002 → ADR-003, ADR-004, na contract aj na testy (reťaz končí pri SC); väzba na LC (`LC-DO-…`) bola odstránená |

## 4. Service Realization a Application Usage

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| A1 | Requirement ↔ AS-ServisneTickety a AS-SpravaUlohAPoziadaviekUdrzby | PASS | `requirements.yaml.realized_by` obsahuje obe; aktualizovaný REQ view (obrázok overený v tejto session) a `architecture-context.yaml` |
| A2 | AS Serving BP; BP Realization BS | PASS | architecture-context (SR view): AS-ServisneTickety→BP-ZaevidovaniePoziadavky, AS-SpravaUlohAPoziadaviekUdrzby→BP-VykonanieUdrzby, BP-VykonanieUdrzby→BS-ServisAUdrzbaIzieb; obrázok SR overený v predošlých behoch tejto session, v tomto behu znova neotvorený |
| A3 | Application Usage AS-ServisneTickety ↔ AI-RecepcneRozhranie | UNKNOWN | AU view tento vzťah nezobrazuje (overené v tejto session); základom je ADR-003 (Accepted), nie model |
| A4 | BS-ServisAUdrzbaIzieb ↔ AS-ServisneTickety | PASS | ADR-003 „iba odvodene"; `service-realization.yaml` aj traceability to zodpovedajú |

## 4a. Component boundaries

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| B1 | AC-UdrzbaAServis nezávisí od iných komponentov | PASS | `components.yaml`: `allowed_dependencies: []`, `uses_services: []`; `tests/test_hranice.py` + grep importov: `src/udrzba_a_servis` neimportuje nič mimo stdlib a vlastného balíka |
| B2 | Dáta vlastní AC-UdrzbaAServis | PASS | `data-objects.yaml` (owner_component); entita `ServisnyTicket` je v `src/udrzba_a_servis/domena.py`; DO-StavIzby sa nemení |
| B3 | AC-HotelovaAplikacia → AC-UdrzbaAServis (smer závislosti) | UNKNOWN | `components.yaml` AC-HotelovaAplikacia nedefinuje; smer podporuje iba `architecture-context.yaml` (Serving AC-UdrzbaAServis → AC-HotelovaAplikacia, SC view); SC view v tejto session neotvorený |
| B4 | Iba štandardná knižnica (ADR-004) | PASS | `test_iba_standardna_kniznica` + grep |
| B5 | Rozhranie volá iba aplikačné API komponentu | PASS | `test_hotelova_aplikacia_pouziva_iba_aplikacne_api_udrzby` |

## 5. Zhoda code s approved contractom

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| C1 | 4 operácie, cesty, metódy, operationId | PASS | `test_operacie_a_kody_zodpovedaju_approved_contractu` číta approved contract; zhoda |
| C2 | Každý dokumentovaný status kód vyvolaný, tvar odpovede podľa schémy | PASS | 20 (operácia, kód) párov z contractu vyvolaných testom; nezávislý skript: 19 odpovedí validovaných voči schémam z contractu (type, enum, const, required, additionalProperties, date-time), 0 odchýlok; content-type `application/json` / `application/problem+json` |
| C3 | Autorizácia per operácia | PASS | testy: create len ACT-Recepcny, zmena stavu len ACT-PracovnikUdrzby, čítanie obe; neznáma rola 403, chýbajúca 401 (profil, ADR-004) |
| C4 | Poradie kontrol 401→403→400→404→409 | PASS | `test_poradie_kontrol` |
| C5 | Čas RFC 3339 UTC | PASS | regex v testoch aj skripte |
| C6 | Správanie mimo contractu | UNKNOWN | Neznáma cesta 404 a iná metóda 405 (problem-details) sú nad rámec contractu. `HEAD` vracia `501 text/html` (nie problem-details), `X-Role` s okolitými medzerami sa akceptuje, `Content-Type` požiadavky sa nekontroluje, výnimka mimo ošetrených chýb (500) nie je ošetrená. Contract a profil to nerozhodujú |
| C7 | Contract sám je interne konzistentný | FAIL | popisy `IdTicketu` a `ServisnyTicket.idTicketu` v approved contracte odkazujú na „otvorený bod O1 v reporte" (uzavretý pridaním `idTicketu` do DO); zároveň I3. Contract som nemenil |

## 6. Pokrytie scenarios a invariants

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| P1 | SC-001..017 testované a prechádzajú | PASS | `python -m unittest discover -s tests`: 33 testov OK |
| P2 | BR-001, BR-002 | PASS | SC-001,005,007,009,014 a testy 403 |
| P3 | BR-003 (história, vznik aj zmeny, neupraviteľná) | PASS | SC-010, `test_historia_sa_neda_upravit_zvonka`; mutácia M3 (bez histórie) zachytená (3 testy) |
| P4 | BR-004 | PASS | SC-008; mutácia M5 (vynútená jedinečnosť) zachytená |
| P5 | BR-005 – správanie | PASS | SC-012 (8 súbežných pokusov: práve jeden 201, ostatné 409) |
| P6 | BR-005 – atomicita je overená deterministicky | UNKNOWN | mutácia M4 (odstránenie zámku v `PametoveUloziste.upravit`) **prežila** – test SC-012 ju nezachytil, takže dôkaz je slabý |
| P7 | Lifecycle | PASS | `test_kazdy_nepovoleny_prechod_je_zamietnuty_a_nic_nezmeni` (všetky neplatné dvojice); mutácia M1 zachytená |
| P8 | QR-001 (503, bez retry a idempotency key) | PASS | SC-011, SC-016, 503 pre všetky 4 operácie; kód nemá retry ani idempotency key |
| P9 | QR-002 (401/403) | PASS | SC-005, 009, 017; mutácie M2, M6, M7 zachytené |
| P10 | Negatívne scenáre mimo `.feature` | PASS | testy 404, neplatné telo, extra polia, prázdna rola |

Mutačné kontroly (na kópii mimo repozitára): M1, M2, M3, M5, M6, M7 – KILLED; M4 – SURVIVED.

## 7. Technológia a nasadenie

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| H1 | Python 3.12 alebo novší (ADR-004) | UNKNOWN | beh iba na 3.14.7 (`py -0`); syntax kompatibilná s 3.12 (S4) |
| H2 | Úložisko in-memory za portom (ADR-004) | PASS | `uloziste.py`: `UlozisteTicketov` + `PametoveUloziste` |
| H3 | Trvalé ukladanie do ART-HotelDb / PostgreSQL | N/A | ADR-004: PostgreSQL adaptér je mimo rozsahu; dáta sa po reštarte stratia |
| H4 | Deployable Artifact vs. Deployment context | N/A | ADR-004: Artifact sa nevytvára; `deployment.yaml` prázdny |
| H5 | GAP Analysis | N/A | `gap-analysis.md`: NOT YET PERFORMED; Requirement je approved a nezávisí od gapu (AGENTS §6) |

## 8. ADR, approval a otvorené otázky

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| D1 | ADR-002, ADR-003, ADR-004 | PASS | všetky `Status: Accepted`; ADR-001 je príklad bez statusu a nepoužíva sa |
| D2 | Approval záznam zhodný s contractom | PASS | `approval.yaml`: contract_id, version 0.1.0 = `info.version`, spec 0.1.0, `unresolved_decisions: []` |
| D3 | Pull request schválenia | UNKNOWN | `approved_in_pull_request: null` |
| D4 | Approved contract sa od schválenia nezmenil | UNKNOWN | súbory sú v git untracked, žiadny hash ani commit |
| D5 | Business význam potvrdený človekom | UNKNOWN | BR-001..005 a lifecycle už nemajú `status`; nie je zaznamenané, kto ich potvrdil; DoD IMPLEMENT_CHANGE vyžaduje potvrdenie významu |
| D6 | Otvorené otázky v modeli | UNKNOWN | `architecture-context.yaml`: R-EvidenciaServisnychTicketov realizuje Principle, nie Goal („potvrdiť zámer"); hranica voči R-PrepojenieAktualizacieUlohMedziOddeleniami a R-RealTimeAktualizaciaUloh neurčená |
| D7 | Pracovné dokumenty sú aktuálne | FAIL | `spec/drafts/DRAFT-R-EvidenciaServisnychTicketov.md` (DEC-2..5) a `reports/DESIGN-CONTRACT-…` (O1..O8) vedú ako otvorené body, ktoré uzavreli ADR-003/004, profil a DO. Nejde o autoritatívne vstupy, ale zavádzajú |

## 9. Súhrn problémov (FAIL) a otvorených dôkazov (UNKNOWN)

- **FAIL I3 / C7:** `LC-DO-UdrzbovaPoziadavka` v approved contracte neexistuje v spec; popisy odkazujú na uzavretý bod O1. Rieši človek (obnoviť `id` v `lifecycles.yaml` alebo nová verzia contractu).
- **FAIL T6:** `traceability.yaml` nemá väzby na ADR-003/004, contract a testy.
- **FAIL D7:** zastarané pracovné dokumenty.
- **UNKNOWN:** S2 (reuse-catalog), S6, A3, B3, C6, P6, H1, D3, D4, D5, D6.
