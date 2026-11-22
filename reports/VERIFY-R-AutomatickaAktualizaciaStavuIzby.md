# VERIFY_CHANGE report – R-AutomatickaAktualizaciaStavuIzby

## Pochopenie úlohy
Overiť, že code a tests (commit `d83d40b`) zodpovedajú approved contractu `stav-izby` 0.1.0 a specifikácii 0.2.0. Report nemení specification, contract, code, tests ani rozhodnutia.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.2.0 (manifest `status: approved`), architektonický baseline B-01, approved contract `stav-izby` 0.1.0 (`stav-izby.approval.yaml`: approved, Flóra, 2026-11-22, `unresolved_decisions: []`). Pracovný strom je čistý (`git diff HEAD` prázdny). Medzi approval commitom `58e4dc0` a `HEAD` sa nezmenil žiadny súbor v `spec/contracts`, `spec/requirements`, `spec/application` ani `spec/architecture/decisions`.

## Použité autoritatívne vstupy
Approved contract a mapping `spec/contracts/approved/stav-izby.*`, requirements.yaml (DEC-1..9), business-rules.yaml (BR-006..011), quality-requirements.yaml (QR-003, QR-004), lifecycles.yaml, data-objects.yaml, interactions.yaml, components.yaml, service-realization.yaml, traceability.yaml, features US-003/US-004, ADR-003/004/005, contract-design-profile.yaml; realizácia `src/`, `tests/`. Obrázky B-01 otvorené v tejto práci: service-realization, application-usage, application-structure, application-cooperation, BPC02; ostatné neotvorené.

## Výsledky kontrol
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax Python (src, tests) | PASS | `python -m py_compile src/*/*.py tests/*.py` bez chyby |
| 2 | Syntax YAML contractu, mappingu, traceability | UNKNOWN | PyYAML ani validátor nie je k dispozícii; čiastočne PASS: žiadne tabulátory, všetky `$ref` v contracte sa rozrešia, 3 operationId a 3 cesty |
| 3 | Formálna validácia OpenAPI 3.1 | UNKNOWN | nástroj nie je k dispozícii |
| 4 | Testy | PASS | `python -m unittest discover -s tests`: Ran 65, OK (34 pôvodných + 31 nových) |
| 5 | Existencia použitých IDs (SC, BR, QR, INT, US, ADR, AS, AC, DO, BP, ACT…) v contracte, mappingu, code a testoch | PASS | všetky nájdené v spec; jediná nenájdená hodnota `ACT-Ina` je zámerná neznáma rola v testoch (ADR-004: neznáma rola 403), nie spec ID |
| 6 | Zhoda scenárov: features ↔ testy | PASS | SC-018..SC-032 sú vo features (US-003, US-004) aj v `test_stav_izby_akceptacia.py`, bez rozdielu v oboch smeroch |
| 7 | Zhoda scenárov: requirements.yaml ↔ mapping ↔ contract | PASS | requirements a mapping obsahujú SC-018..032; contract SC-018..032 okrem SC-024, ktorý mapping vedie ako `[]` s vysvetlením (BR-007, schválené ako O7) |
| 8 | Contract ↔ code: cesty, operationId, kódy | PASS | `test_operacie_a_kody_zodpovedaju_approved_contractu`: 3 cesty a 14 dvojíc (operácia, kód) v contracte = tabuľka prípadov |
| 9 | Contract ↔ code: každý dokumentovaný kód sa reálne vyvolá, chyby sú `application/problem+json` | PASS | `test_kazdy_dokumentovany_kod_je_vyvolany_so_spravnym_typom_obsahu` |
| 10 | Contract ↔ code: tvar `StavIzby`, `zmenil` a `zmeneneKedy` null pre izbu bez záznamu, čas RFC 3339 UTC | PASS | `test_tvar_stavu_izby`, SC-027, SC-028 |
| 11 | Autentifikácia a autorizácia (X-Role: 401, 403; zápis iba ACT-PracovnikUdrzby; čítanie obaja) | PASS | SC-022, 029, 031; `test_poradie_kontrol`, `test_prazdna_rola_je_401` |
| 12 | Error behavior: 400 neplatná hodnota, 409 rovnaký stav, 503 nedostupnosť bez retry | PASS | SC-023, 025, 026, 032; kód nemá retry ani push |
| 13 | Lifecycle LC-DO-StavIzby (oba prechody, počiatočný stav Pripravena) | PASS | SC-018, 019, 027; `DomenaStavuIzbyTest` |
| 14 | BR-006 (oprávnenia) | PASS | SC-020, 021, 022, 031; `test_recepcny_iba_cita` |
| 15 | BR-007 (ticket nemení stav izby) | PASS | SC-024; ticketové služby v `sluzby.py` nemajú prístup k úložisku izieb |
| 16 | BR-008 (hodnoty a zmeny) | PASS | SC-025, 026; unit testy domény a služby |
| 17 | BR-009 (izba bez záznamu, zoznam iba zaznamenaných) | PASS | SC-027, 030; `test_izba_sa_neoveruje_a_nema_404` |
| 18 | BR-010 (rola a čas poslednej zmeny, bez histórie) | PASS | SC-028; úložisko drží jeden záznam na izbu |
| 19 | BR-011 (súbeh, bez zámku, posledný platný zápis, prehratý zápis 409) | PASS s poznámkou | `SubehStavuIzbyTest` (8 paralelných zápisov: 1× OK, 7× 409); zápis je atomický pod zámkom v `PametoveUlozisteStavovIzieb.zaznamenat`. Test nie je deterministickým dôkazom absencie race, a BR-011 nemá scenár (prijaté v approval.yaml, O2) |
| 20 | QR-003 (zmena viditeľná pri najbližšom čítaní, chyba pri nedostupnosti, bez retry/push) | PASS | SC-020, 021, 023, 032 |
| 21 | Architecture boundaries: `udrzba_a_servis` nezávisí od `hotelova_aplikacia`, rozhranie importuje iba `udrzba_a_servis`, iba štandardná knižnica | PASS | `test_hranice.py` (3 testy) a prehľad importov v `src/` |
| 22 | Zodpovednosť: DO-StavIzby mení iba AC-UdrzbaAServis; AS-RealTimeStavIzieb poskytuje AC-UdrzbaAServis, vystavuje AI-RecepcneRozhranie | PASS | components.yaml, ADR-005; zápis je iba v `RealTimeStavIzbiebSluzba` (src/udrzba_a_servis) |
| 23 | Service Realization: AS-RealTimeStavIzieb ↔ BP-AktualizaciaStavuIzby, Pracovník údržby priradený | PASS | obrázky SR a BPC02 |
| 24 | Application Structure: Údržba a servis → Stav izby, Aktuálny stav izieb agreguje komponenty, Recepčné rozhranie v Hotelovej aplikácii | PASS | obrázok AST |
| 25 | Application Usage: AS-RealTimeStavIzieb ↔ Recepčné rozhranie | UNKNOWN | AU view túto väzbu nezobrazuje; opiera sa o ADR-005 (Accepted, DEC-4) a prijatú poznámku O1 v approval.yaml; model väzbu nepotvrdzuje |
| 26 | Traceability: Requirement → BR-006..011, QR-003, QR-004, SC-018..032, INT-003/004 → AS, INT → contract, contract → test, SC → test, BR-007..011 → test | PASS | traceability.yaml riadky 239–381 |
| 27 | Traceability: BR-006, QR-003 a QR-004 → test alebo scenár | FAIL | v traceability.yaml neexistuje žiadny riadok s `from: BR-006`, `from: QR-003` ani `from: QR-004`; BR-007..011 majú riadok na test. Pre R-EvidenciaServisnychTicketov existujú rovnaké väzby (BR-001, QR-001, QR-002 → SC). Dôkaz testov existuje (kontrola 14, 20), chýba iba zápis väzby |
| 28 | Traceability: BR-006..010 → SC | FAIL | traceability.yaml má pre BR-006..010 väzbu iba na test (007..010) alebo žiadnu (006), nie na SC; pole `scenarios` v business-rules.yaml ich uvádza |
| 29 | ADR stav | PASS | ADR-003, ADR-004, ADR-005: Accepted; nové ADR nie je potrebné (žiadna nová technológia ani hranica) |
| 30 | Otvorené otázky | PASS | `unresolved_decisions: []`; accepted_notes O1..O8 sú prijaté |
| 31 | Deployable Artifact | not applicable | F13 v requirements.yaml; ADR-005: sa nevytvára; v repozitári nie je žiadny |
| 32 | Technológia a deployment (PostgreSQL, ART-HotelDb) | not applicable | technology-context.yaml (potvrdila Adriana): adaptér mimo rozsahu |
| 33 | Reuse catalog a GAP Analysis | not applicable | reuse-catalog.yaml a gap-analysis.md sa Requirementu netýkajú (Requirement je odôvodnený existujúcimi Goalmi); potvrdenie not applicable patrí človeku |
| 34 | Formálna kontrola proti reálnej sieti, výkon, perzistencia | UNKNOWN | testy bežia lokálne nad in-memory úložiskom; SLA nie je určené |

## Decision required / ADR
DECISION REQUIRED: žiadne. Odporúčané zapísať človekom (nič som nezapísala):
- Doplniť do traceability.yaml riadky `BR-006` → SC-020, 021, 022, 031 / tests a `QR-003`, `QR-004` → SC a tests (kontroly 27, 28).
- Zvážiť, či ostane BR-011 bez scenára (kontrola 19).

## Traceability summary
R-AutomatickaAktualizaciaStavuIzby → BP-AktualizaciaStavuIzby → AS-RealTimeStavIzieb → AC-UdrzbaAServis → DO-StavIzby; INT-003/INT-004 → `stav-izby` → `tests/test_stav_izby_contract.py`; SC-018..032 → `tests/test_stav_izby_akceptacia.py`; BR-007..011 → testy; BR-006, QR-003, QR-004 sú overené testami, ale v traceability.yaml bez väzby.

Súhrn (34 kontrol): PASS 25, FAIL 2 (kontroly 27, 28: chýbajúce traceability riadky), UNKNOWN 4 (kontroly 2, 3, 25, 34), not applicable 3 (kontroly 31–33). Žiadny FAIL sa netýka správania code voči contractu.
