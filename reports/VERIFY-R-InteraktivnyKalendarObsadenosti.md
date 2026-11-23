# VERIFY_CHANGE report – R-InteraktivnyKalendarObsadenosti

## Pochopenie úlohy
Overiť, že code a tests (commit `7b3e950`) zodpovedajú approved contractu `kalendar-obsadenosti` 0.1.0 a specifikácii 0.5.0. Report nemení specification, contract, code, tests ani rozhodnutia; jediný zápis je tento nový súbor.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.5.0 (manifest `status: approved`), B-01, approved contract `kalendar-obsadenosti` 0.1.0 (`kalendar-obsadenosti.approval.yaml`: approved, Adriana, 2026-11-23, `unresolved_decisions: []`). Pracovný strom: jediná neuložená zmena je `spec/prompts/verify-change.md` (prompt). `spec/contracts`, `src` a `tests` sú zhodné s HEAD; od commitu `8f8a2a6` (approval contractu) sa zmenili iba kód, testy, reporty a prompt `implement-change.md`.

## Použité autoritatívne vstupy
Approved contract, mapping a approval `kalendar-obsadenosti`; approved `stav-izby` (čítaný INT-006); requirements.yaml (DEC-1..19), business-rules (BR-012..018), quality-requirements (QR-006..008), lifecycles (LC-DO-ZaznamRezervacie), components, data-objects, interactions, service-realization, actors-processes, ADR-003..006, features US-007..010 (SC-036..078), traceability.yaml; realizácia `src/`, `tests/`. Obrázky B-01 SR, AU, AST, REQ, BPC01, IS, ACO som čítala v PREPARE_SPEC tejto práce; súbory sú zhodné s HEAD. V tomto behu som ich neotvárala znova. MOT, SC, TECH, TU, ORG a BPC02–04 neotvorené.

## Výsledky kontrol
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax Python (src, tests) | PASS | `python -m py_compile src/*/*.py tests/*.py` bez chyby |
| 2 | Syntax všetkých `spec/**/*.yaml` | PASS | PyYAML načítal 26 súborov bez chyby |
| 3 | Interná konzistencia contractu | PASS | všetkých 20 `$ref` sa rozrieši; 4 operationId a 4 cesty; mapping `scenario_coverage` = x-scenarios contractu = acceptance_scenarios Requirementu (43 = 43, bez rozdielu) |
| 4 | Formálna validácia OpenAPI 3.1 | UNKNOWN | `openapi-spec-validator` nie je k dispozícii; approval.yaml to tiež uvádza ako nevykonané |
| 5 | Existencia použitých IDs | PASS | všetky SC, BR, QR, INT, US, ADR, AS, AC, DO, BP, LC, ACT, R, G v contracte, mappingu a traceability riadkoch tohto Requirementu existujú v spec |
| 6 | Testy | PASS | `python -m unittest discover -s tests`: Ran 137, OK; SC-061 a test súbehu úložiska 5× opakovane OK |
| 7 | Zhoda scenárov: features ↔ requirements ↔ contract ↔ testy | PASS | features SC-036..078 (43) = requirements = contract = mapping; v `test_kalendar_akceptacia.py` presne 43 testov `test_SC_nnn`, bez duplicít a bez rozdielu |
| 8 | Scenáre naviazané na BR/QR (feature tag ↔ business-rules a quality-requirements) | PASS | každý scenár uvedený v BR-012..018 a QR-006..008 má v features príslušný tag |
| 9 | Contract ↔ code: cesty, operationId, kódy | PASS | `test_operacie_a_kody_zodpovedaju_approved_contractu` číta approved YAML; 22 dvojíc (operácia, kód) vyvolaných, správny typ obsahu (`application/problem+json` pre chyby) |
| 10 | Contract ↔ code: tvary odpovedí | PASS | nezávislý probe (mini validátor schém z approved contractu) nad 200, 201, 400, 401, 403, 404, 409, 503: 0 chýb (povinné polia, enum, `const`, formát dátumu a času, bez nadbytočných polí) |
| 11 | BR-013, QR-008: údaje hosťa sa nevracajú | PASS | SC-042, SC-049 a test tvaru; `host` nie je v žiadnom JSON mapperi (`rezervacia_na_json`, `kalendar_na_json`, `detail_na_json`); probe s hosťom v dátach |
| 12 | LC-DO-ZaznamRezervacie a BR-014, BR-016 | PASS | `PRECHODY = {Rezervovana: Ubytovana, Ubytovana: Odhlasena}` zodpovedá lifecycles.yaml; neplatné prechody nič nezmenia (`test_nepovolene_prechody_nic_nezmenia`); iba posledná zmena (rola, čas) |
| 13 | BR-012, BR-017, DEC-17: príznaky a zobrazené izby | PASS | SC-036..043; probe: izba 103 s rezerváciou Odhlasena sa zobrazí bez príznakov, izba 104 so záznamom VUdrzbe je blokovaná vo všetkých dňoch; `od == do` a dlhé obdobie 200; `od > do` 400 |
| 14 | BR-015, DEC-11, DEC-15: check-in/out nemenia stav izby; check-in do VUdrzbe zamietnutý; check-out stav nečíta | PASS | SC-053, 054, 060, 064, 068; `test_check_out_nepouziva_stav_izby`; adaptér volá iba čítanie (`test_stav_izby_sa_nezapisuje`) |
| 15 | DEC-19 poradie kontrol (401, 403, 404, 409, potom 503 / IzbaVUdrzbe; 403 pred 400) | PASS | `test_poradie_kontrol_pri_check_ine`, `test_poradie_kontrol_pri_citani`; kód `sluzby.py` |
| 16 | BR-018: súbeh a bez dátumového obmedzenia | PASS s poznámkou | SC-061: 8 súbežných zápisov = 1× 201 + 7× 409, 5 opakovaní OK; atomická zmena pod zámkom v `uloziste.py`. Poznámka: test nie je deterministickým dôkazom absencie race. SC-062 a SC-069 bežia na dnešný dátum (2026-11-23), teda pred `od`; prípad „check-out po `do`“ (SC-069) test fakticky nevyvoláva. Kód žiadne porovnanie s `od` a `do` pri zápise nemá (čítanie `sluzby.py`) |
| 17 | QR-007: 401 a 403 pri každej operácii, neznáma rola 403, prázdna rola 401 | PASS | SC-045, 046, 059, 070, 071, 074, 075, 076; probe: rola `ACT-Ina` = 403; contract test (401 a 403 pre všetky 4 operácie) |
| 18 | QR-006: 503 bez retry, check-out nezávisí od stavu izieb | PASS | SC-047, 060, 068, 073, 077; kód nemá retry |
| 19 | Architecture boundaries (components.yaml) | PASS | AST analýza importov: `recepcia_a_rezervacie` a `udrzba_a_servis` nemajú iné lokálne importy; `hotelova_aplikacia` importuje oba (adaptér INT-006 a rozhranie); `test_hranice.py` a `test_hranice_kalendar.py` (7 testov) OK; iba štandardná knižnica |
| 20 | Allowed dependency AC-RecepciaARezervacie → AC-UdrzbaAServis iba čítanie (ADR-006) | PASS | `vnutorne_volania.py` volá `zobrazit` a `zoznam` pod `ACT-Recepcny`; žiadne `zaznamenat` mimo existujúceho rozhrania stavu izby |
| 21 | Dependency v modeli | UNKNOWN | ACO a AST väzbu AC-RecepciaARezervacie → AC-UdrzbaAServis nezobrazujú; platí iba ADR-006 (Accepted) a DEC-5, DEC-12 |
| 22 | Application Usage: AS-SpravaRezervaciiACheckIn ↔ Recepčné rozhranie | PASS | AU (čítané v PREPARE_SPEC): AS je pripojená na Recepčné rozhranie; `interactions.yaml` INT-005 |
| 23 | Service Realization: AS-SpravaRezervaciiACheckIn obsluhuje BP-CheckIn a BP-CheckOut; Recepčný priradený | PASS | SR (čítané v PREPARE_SPEC); service-realization.yaml |
| 24 | Service Realization: AS-RealTimeStavIzieb ↔ BP-CheckIn a BP-CheckOut | UNKNOWN | SR ju neobsluhuje; zápis vychádza z DEC-3, DEC-5 (zaznamenané v `model_notes`) |
| 25 | Traceability: Requirement → Goal, BP, AS, INT, DO, BR, QR, US, SC, ADR | PASS | traceability.yaml: R → 43/43 SC, BR-012..018, QR-006..008, US-007..010, INT-005, INT-006, ADR-004, ADR-005, ADR-006; rule/QR → SC hrany zodpovedajú zoznamom `scenarios` v spec bez chýbajúcej |
| 26 | Traceability: contract, SC, BR/QR a komponent → test | FAIL | v traceability.yaml neexistuje žiadny riadok na `tests/test_kalendar_akceptacia.py`, `test_kalendar_contract.py`, `test_kalendar_domena_uloziste.py` ani `test_hranice_kalendar.py`. Pre stav-izby a servisne-tickety takéto riadky existujú. Väzba je zatiaľ iba implicitná v názvoch testov (`test_SC_nnn`). Návrh riadkov je v IMPLEMENT-RESULT, zapíše ich človek |
| 27 | ADR a otvorené otázky | PASS | ADR-006 Accepted; v spec nie je ADR v stave Proposed; `unresolved_decisions: []`; DEC-17..19 zapísané; žiadny DECISION REQUIRED |
| 28 | Approval a review | UNKNOWN | DEC-12..19 a Requirement nemajú `reviewed_by`; zápis `approved` preberám bez overenia schválenia |
| 29 | Deployable Artifact a Deployment context | not applicable | DEC-8: nový UI klient, technológia ani deployable Artifact nevzniká; `deployment.yaml` tento Requirement menovite neuvádza, takže potvrdenie not applicable patrí človeku |
| 30 | Work Package, reuse, GAP | UNKNOWN | `implementation-context.yaml` obsahuje iba WP-NasadenieHotelovejAplikacie pre R-EvidenciaServisnychTicketov; GAP Analysis nie je vykonaná; reuse-catalog bez položky |
| 31 | Zmena approved contractov | PASS | `git diff 8f8a2a6 HEAD` nemení `spec/contracts`; stav-izby a servisne-tickety nezmenené; existujúce testy vrátane `test_stav_izby_*` OK |

## Zhrnutie
- PASS: 24 kontrol (z toho 1 s poznámkou, #16).
- FAIL: 1 (#26: v traceability.yaml chýbajú riadky na testy).
- UNKNOWN: 5 (#4, #21, #24, #28, #30).
- Not applicable: 1 (#29).

## Traceability summary
G-PrehladBlokovanychAObsadenychIzieb → R-InteraktivnyKalendarObsadenosti → BP-CheckIn a BP-CheckOut → AS-SpravaRezervaciiACheckIn (AC-RecepciaARezervacie) a AS-RealTimeStavIzieb (čítanie cez adaptér INT-006) → DO-ZaznamRezervacie a DO-StavIzby → BR-012..018, QR-006..008 → SC-036..078 → testy. Reťaz je v traceability.yaml úplná po scenár; posledný článok scenár → test chýba (#26).

## Decision required / ADR
Žiadne DECISION REQUIRED. Na ľudské rozhodnutie: zapísať traceability riadky na testy (#26), formálne validovať contract (#4), potvrdiť not applicable pre deployment a Work Package (#29, #30), prípadne doplniť do SC-069 test s dátumom po `do` (#16). Report nemení specification ani rozhodnutia.
