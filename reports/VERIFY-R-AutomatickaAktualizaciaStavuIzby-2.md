# VERIFY_CHANGE report – R-AutomatickaAktualizaciaStavuIzby (2)

Mode: VERIFY_CHANGE, specification 0.2.0, B-01, approved contract `stav-izby` 0.1.0. Report nemení specification, contract, code, tests ani rozhodnutia. Nadväzuje na `VERIFY-R-AutomatickaAktualizaciaStavuIzby.md` (1); jeho výsledky sa tu preberajú, pokiaľ nie je uvedené inak.

## Čo sa zmenilo oproti (1)
Pracovný strom má jedinú nepotvrdenú zmenu: `spec/traceability/traceability.yaml` (+75 riadkov, vykonal človek). Ostatné súbory sa oproti commitu `d83d40b` nezmenili (`git diff --stat`). Kód, testy a approved contract sú rovnaké.

## Výsledky kontrol
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax Python | PASS | `py_compile src/*/*.py tests/*.py` bez chyby |
| 2 | Syntax YAML a formálna validácia OpenAPI 3.1 | UNKNOWN | PyYAML ani validátor nie je k dispozícii; čiastočne: `traceability.yaml` bez tabulátorov, 152 riadkov bez duplicít, `$ref` contractu sa rozrešia (z (1)) |
| 3 | Testy | PASS | `python -m unittest discover -s tests`: Ran 65, OK |
| 4 | Existencia IDs v nových traceability riadkoch (BR-006..011, QR-003, QR-004, SC-018..032, testové súbory) | PASS | všetky SC a BR/QR sa nachádzajú v spec, 3 testové súbory a `test_hranice.py` existujú |
| 5 | Traceability BR-006..010 → SC zodpovedá poľu `scenarios` v business-rules.yaml | PASS | porovnanie množín: BR-006 (018–022, 030, 031), BR-007 (024), BR-008 (018, 019, 025, 026), BR-009 (027, 030), BR-010 (028) sú zhodné |
| 6 | Traceability QR-003 → SC zodpovedá `scenarios` v quality-requirements.yaml | PASS | SC-020, 021, 023, 032 zhodné |
| 7 | Traceability QR-004 → SC | PASS | SC-022, 029, 031 zodpovedajú `measure` v QR-004 (QR-004 nemá pole `scenarios`) |
| 8 | Traceability pravidlo/QR → test | PASS | BR-006 → test_stav_izby_domena_uloziste.py; BR-007 → acceptance; BR-008..011 → domena_uloziste; QR-003 → acceptance; QR-004 → contract testy |
| 9 | Traceability Requirement → BR, QR, SC; INT → AS; INT → contract; contract → test; SC → test | PASS | traceability.yaml (nezmenené z (1)) |
| 10 | BR-011 → SC | PASS s poznámkou | business-rules.yaml má `scenarios: []`, traceability ide na test (`SubehStavuIzbyTest`); prijaté ako O2 v approval.yaml |
| 11 | Zhoda code s contractom (cesty, operationId, 14 dvojíc operácia/kód, typy obsahu, tvar `StavIzby`) | PASS | `test_stav_izby_contract.py`, všetko prechádza |
| 12 | Pokrytie scenárov SC-018..032 | PASS | 15 testov `test_SC_0xx_*`; features ↔ testy bez rozdielu |
| 13 | Invarianty BR-006..BR-011 a lifecycle LC-DO-StavIzby | PASS | testy (1)–(2) z predchádzajúceho reportu, nezmenené |
| 14 | QR-003 a QR-004 (401, 403, 503, bez retry a push) | PASS | SC-020..023, 029, 031, 032 |
| 15 | Architecture boundaries | PASS | `test_hranice.py` (3 testy) prechádza; imports nezmenené |
| 16 | Service Realization a Application Structure | PASS | obrázky SR, BPC02, AST (otvorené v tejto práci) |
| 17 | Application Usage: AS-RealTimeStavIzieb ↔ Recepčné rozhranie | UNKNOWN | AU väzbu nezobrazuje; opiera sa o ADR-005 (Accepted, DEC-4) a O1 v approval.yaml |
| 18 | ADR stav a otvorené otázky | PASS | ADR-003/004/005 Accepted; `unresolved_decisions: []` |
| 19 | Approved contract a spec bez zmeny | PASS | `git diff d83d40b` nemá zmenu v `spec/contracts`, requirements, application ani ADR; jediná zmena je traceability.yaml |
| 20 | Deployable Artifact, technológia a deployment, reuse catalog, GAP Analysis | not applicable | F13, ADR-005, technology-context.yaml; potvrdenie not applicable patrí človeku |
| 21 | Správanie nad reálnou sieťou, výkon, perzistencia | UNKNOWN | testy bežia lokálne nad in-memory úložiskom; SLA nie je určené |

Súhrn (21 kontrol): PASS 15, FAIL 0, UNKNOWN 3 (kontroly 2, 17, 21), not applicable 1 (kontrola 20); PASS s poznámkou je započítané medzi PASS.

## Stav oproti reportu (1)
Kontroly 27 a 28 z (1) (chýbajúce traceability pre BR-006, QR-003, QR-004 a BR-006..010 → SC) sú teraz **PASS**: riadky doplnil človek a zhodujú sa s poľami `scenarios` v spec. Ostatné UNKNOWN z (1) zostávajú.

## Decision required / ADR
DECISION REQUIRED: žiadne. Zmenu `traceability.yaml` zatiaľ nikto necommitol (`git status`: `M spec/traceability/traceability.yaml`).

## Traceability summary
R-AutomatickaAktualizaciaStavuIzby → BP-AktualizaciaStavuIzby → AS-RealTimeStavIzieb → AC-UdrzbaAServis → DO-StavIzby; INT-003/INT-004 → `stav-izby` → contract testy; BR-006..010 → SC → acceptance/unit testy; BR-011 → `SubehStavuIzbyTest`; QR-003, QR-004 → SC a testy. Úplné pre všetky pravidlá a QR tejto zmeny.
