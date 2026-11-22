# VERIFY_CHANGE report – R-PrepojenieAktualizacieUlohMedziOddeleniami

## Pochopenie úlohy
Overiť, že pre R-PrepojenieAktualizacieUlohMedziOddeleniami (DEC-1 A: bez nových scenárov, rules, contractu a code) je spec konzistentná a že existujúce testy, code a approved contracty pokrývajú jeho scenáre. Report nemení specification, contract, code, tests ani rozhodnutia.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.4.0 (manifest `status: approved`), architektonický baseline B-01, approved contracty `servisne-tickety` 0.1.1 a `stav-izby` 0.1.0 (bez zmeny; nový contract nevznikol). Pracovný strom je čistý (`git status` prázdny). Medzi commitom `e41ac42` a `HEAD` sa nezmenil žiadny súbor v `src`, `tests` ani `spec/contracts`.

## Použité autoritatívne vstupy
requirements.yaml (Requirement, DEC-1 A, DEC-2 A, DEC-3 B, scope_notes), business-rules.yaml, quality-requirements.yaml, interactions.yaml, components.yaml, service-realization.yaml, actors-processes.yaml, glossary.md, technology-context.yaml, features US-001..US-006, traceability.yaml, approved contracty a mappingy, ADR-002..005; realizácia `src/`, `tests/`. Obrázky B-01 otvorené v tejto session: MOT, REQ, SC, ORG, SR, AU, AST, ACO, BPC02; neotvorené (UNKNOWN): BPC01/03/04, IS, TU, TECH.

## Výsledky kontrol
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax Python (src, tests) | PASS | `py_compile src/*/*.py tests/*.py` bez chyby |
| 2 | Syntax YAML a formálna validácia OpenAPI 3.1 | UNKNOWN | PyYAML ani validátor nie je k dispozícii; čiastočne: `traceability.yaml` a `requirements.yaml` bez tabulátorov, `traceability.yaml` bez duplicitných riadkov |
| 3 | Testy | PASS | `python -m unittest discover -s tests`: Ran 68, OK |
| 4 | Existencia scenárov z `acceptance_scenarios` (SC-001, 007, 014, 020, 021, 030, 033, 034, 035) vo features | PASS | všetkých 9 nájdených (`@SC-0xx` v US-001..US-006 features) |
| 5 | Každý z týchto scenárov má acceptance test | PASS | `test_SC_0xx_*` existuje pre všetkých 9 v `test_akceptacia.py`, `test_stav_izby_akceptacia.py`, `test_real_time_uloh_akceptacia.py`; testy prechádzajú (kontrola 3) |
| 6 | Množina SC v `acceptance_scenarios` = množina SC v traceability riadkoch Requirementu | PASS | porovnanie množín zhodné (9 = 9) |
| 7 | Traceability Goal → Requirement | PASS | 4 Goals (nepriamo cez PRC) v traceability.yaml |
| 8 | Traceability Requirement → AS, BP, INT-001/002, DO, QR-003, QR-005, BR-001, BR-002, ADR-002/003/004 | PASS | riadky `from: R-Prepojenie…` (21 cieľov) zodpovedajú requirements.yaml, components.yaml, service-realization.yaml, interactions.yaml, actors-processes.yaml |
| 9 | Pravidlo/QR → scenár | PASS | BR-001 → SC-001, 007, 033; BR-002 → SC-014, 034, 035; QR-003 → SC-020, 021; QR-005 → SC-033..035 |
| 10 | Scenár → test | PASS | `SC-001` → `test_akceptacia.py` (rozsah SC-001..017), `SC-018` → `test_stav_izby_akceptacia.py` (rozsah SC-018..032, pokrýva SC-020, 021, 030), `SC-033/034/035` → `test_real_time_uloh_akceptacia.py`; SC-007 a SC-014 patria do rozsahu SC-001..017 (riadok kryje scenáre „každý má vlastný test“) |
| 11 | Requirement → test priamo | UNKNOWN | traceability.yaml nemá priamy riadok Requirement → test; reťazec ide cez SC → test (kontroly 6, 10), čo zodpovedá vzoru ostatných Requirementov |
| 12 | Traceability story → Requirement | not applicable | DEC-1 A: žiadna nová story; scenáre patria US-001..US-006 iných Requirementov |
| 13 | Zhoda code s contractom | PASS | contract testy `test_contract.py` (servisne-tickety) a `test_stav_izby_contract.py` (stav-izby) prechádzajú; `src` sa nezmenil |
| 14 | Mapovanie scenárov na approved operácie | PASS | SC-001, 007, 014 v mappingu `servisne-tickety`; SC-020, 021, 030 v mappingu `stav-izby`; SC-033..035 pokryté mimo mappingu podľa DEC-5 (B) pri R-RealTimeAktualizaciaUloh |
| 15 | Architecture boundaries | PASS | `test_hranice.py` prechádza (3 testy); `src/` bez zmeny |
| 16 | Práva podľa DEC-2 (údržba zapisuje, recepcia číta, bez nových oprávnení) | PASS | SC-005, SC-009 (zápis tickety), SC-022 (zápis stav izby), SC-020, SC-033 (čítanie recepčným) v testoch; approved contracty bez zmeny |
| 17 | Invarianty a lifecycle (BR-001..BR-011, LC-DO-UdrzbovaPoziadavka, LC-DO-StavIzby) | PASS | `test_domena.py`, `test_uloziste.py`, `test_stav_izby_domena_uloziste.py` prechádzajú; nové pravidlá sa nepridali |
| 18 | Service Realization a Application Structure | PASS | AS-SpravaUlohAPoziadaviekUdrzby poskytuje AC-UdrzbaAServis, `allowed_dependencies: []`; obrázky REQ, SC, SR, AST |
| 19 | Application Usage: AS-ServisneTickety / AS-RealTimeStavIzieb ↔ Recepčné rozhranie | UNKNOWN | AU view tieto väzby nezobrazuje; opiera sa o ADR-003/ADR-005 (Accepted), prijaté v approval.yaml |
| 20 | `realized_by` (iba AS-SpravaUlohAPoziadaviekUdrzby) vs. scenáre stavu izby a ticketov | PASS | DEC-3 (B): pokrytie cez R-AutomatickaAktualizaciaStavuIzby a R-EvidenciaServisnychTicketov je zapísané ako rozhodnutie; zhodné s REQ view |
| 21 | Glossary „Oddelenie“ vs. model | PASS s poznámkou | glossary určuje Recepcia = ACT-Recepcny, Údržba = ACT-PracovnikUdrzby; ORG view tieto oddelenia neobsahuje (oddelenie je textová definícia, nie prvok modelu) |
| 22 | ADR stav a otvorené otázky | PASS | ADR-002..005 Accepted; DEC-1..DEC-3 rozhodnuté; žiadny ADR sa nevyžaduje |
| 23 | Deployable Artifact, technológia a deployment, reuse catalog, GAP Analysis | not applicable | technology-context.yaml a scope_notes (technológia ako ADR-004); potvrdenie not applicable patrí človeku |
| 24 | Správanie nad reálnou sieťou, súbeh, trvalé úložisko | UNKNOWN | testy bežia lokálne nad in-memory úložiskom (ADR-004) |

Súhrn (24 kontrol): PASS 18 (vrátane 1 s poznámkou), FAIL 0, UNKNOWN 4 (kontroly 2, 11, 19, 24), not applicable 2 (kontroly 12, 23). Kontrola 10 sa opiera o rozsahové riadky traceability (SC-001..017, SC-018..032).

## Decision required / ADR
DECISION REQUIRED: žiadne. ADR draft nie je potrebný.

## Traceability summary
G-AutomatizaciaHotelovychProcesov / G-CentralizaciaUdajovAUloh / G-DigitalnyZoznamUloh / G-PriamePrepojenieOddeleni ← (cez PRC-AutomatizovaneProcesyAUlohy) R-PrepojenieAktualizacieUlohMedziOddeleniami → AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis; → BP-VykonanieUdrzby; → INT-001/INT-002 → approved `servisne-tickety`; stav izby cez R-AutomatickaAktualizaciaStavuIzby → approved `stav-izby`; → BR-001, BR-002, QR-003, QR-005, ADR-002/003/004; → 9 scenárov → acceptance testy. Reťazec Requirement → Scenario → test je úplný nepriamo; žiadne nové code ani contract.
