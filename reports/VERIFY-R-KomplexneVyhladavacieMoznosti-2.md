# VERIFY_CHANGE report 2 – R-KomplexneVyhladavacieMoznosti

Mode: VERIFY_CHANGE, specification baseline 0.6.0, architektonický baseline B-01. Approved contract: vyhladavanie-rezervacii 0.1.0 (approval: Adriana, `unresolved_decisions: []`, 8 prijatých poznámok vrátane N7).
Opakovaná verifikácia po zapracovaní V-10 z `reports/VERIFY-R-KomplexneVyhladavacieMoznosti.md` (DEC-17, BR-024, SC-099, N7). Špecifikáciu, contract, code, testy ani rozhodnutia som nemenila; testy som iba spustila.

## Zhrnutie
PASS 16, FAIL 1, UNKNOWN 2, not applicable 1. Predchádzajúci FAIL V-10 je vyriešený. Nový nález: anotácie approved openapi nezodpovedajú aktualizovanému mappingu (V-09).

## Čo sa zmenilo od prvého reportu
- spec: DEC-17, BR-024 (invariant), SC-099, US-011 (BR-024, SC-099), `acceptance_scenarios` (21 scenárov), traceability (R→BR-024, BR-024→test, operácia→SC-099);
- approved mapping: pravidlo BR-024, SC-099 (negatívny 503), `rule_coverage` BR-024; approval: poznámka N7. `vyhladavanie-rezervacii.openapi.yaml` je nezmenený (verzia 0.1.0);
- code: `ProfilHostaChyba` vo `vyhladavanie.py`, mapovanie na 503 v `recepcne_rozhranie.py`; test `test_SC_099`.

## Výsledky kontrol

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | Syntax YAML | PASS | všetky `spec/**/*.yaml` sa načítali; openapi 3.1.0, verzia 0.1.0 zhodná s approval 0.1.0 |
| V-02 | Syntax Python | PASS | všetky `src/**/*.py` a `tests/*.py` sa skompilovali |
| V-03 | Formálna validácia OpenAPI nástrojom | UNKNOWN | nástroj nebol použitý; approval uvádza, že nebola vykonaná |
| V-04 | Existencia ID v contracte a mappingu | PASS | skript: žiadne chýbajúce ID (vrátane BR-024) |
| V-05 | Scenáre: spec ↔ testy ↔ mapping | PASS | 21 scenárov SC-079..099 v `.feature`; rovnakých 21 v `acceptance_scenarios`, `scenario_coverage` mappingu a v testoch; rozdiel prázdny |
| V-06 | Rules a QR → scenáre | PASS | BR-019..024 a QR-009..011 majú `status: approved` a odkazujú iba na existujúce scenáre; tagy `@BR-` vo features sú zapísané v zoznamoch BR (BR-024 ↔ SC-099) |
| V-07 | Traceability Requirement → Goal, proces, AS, komponent, INT, DO, rules, QR, ADR | PASS | traceability.yaml: G→R, R→BP-PrijatieRezervacie, R→AS-VyhladavanieRezervacii, AS→AC-RecepciaARezervacie, R→INT-007, R→DO-*, R→BR-019..024, R→QR-009..011, INT-007→ADR-002, ADR-004 |
| V-08 | Traceability operácia → scenáre, contract/rule → test | PASS | `vyhladatRezervacie`→SC-079..099 (všetkých 21); contract→`test_vyhladavanie_contract.py`; BR-019..024→testy; cieľové súbory existujú |
| V-09 | Traceability: neúplné väzby | UNKNOWN | stále chýba R→BS-SpravaRezervacii a BP→BS, R→SC, R→DEC-17 a väzba na zdrojový kód; BR-024→SC-099 chýba (ostatné BR majú jednu väzbu na scenár). Spec povinné väzby nepredpisuje |
| V-10 | Zhoda code s contractom: chýbajúci profil hosťa | PASS | `vyhladavanie.py`: `meno is None` → `ProfilHostaChyba`; `recepcne_rozhranie.py`: mapované na 503 `application/problem+json`; test SC-099: stav 503 a odpoveď neobsahuje `menoHosta`. Contract schéma (`string`) je splnená, `null` sa nevráti |
| V-11 | Zhoda code s contractom: cesta, operácia, parametre, kódy | PASS | `test_vyhladavanie_contract`: cesta `/rezervacie`, `vyhladatRezervacie`, 6 parametrov, množina kódov {200, 400, 401, 403, 503} sa zhoduje s vyvolanými |
| V-12 | Zhoda code s contractom: pravidlá správania | PASS | testy SC-079..098 (AND kritériá, čiastočná zhoda mena, prekrytie obdobia, 400 pri neplatnom vstupe, prázdny výsledok 200, všetky stavy, zoradenie, poradie 401/403/400/503) |
| V-13 | Invarianty BR-020, BR-023, BR-024, DEC-10 | PASS | SC-090, SC-092, SC-099 a unit/hraničné testy; `vyhladavanie.py` neobsahuje `porty`, `udrzba_a_servis`, `logging`, `print(` (skript) |
| V-14 | Hranice komponentov | PASS | `test_hranice_kalendar` a `HraniceVyhladavaniaTest`; `vyhladavanie.py` importuje iba stdlib a `.domena`, `.sluzby`, `.uloziste`; SC-098: bez stavu izieb |
| V-15 | Vlastníctvo DO-ProfilHosta | PASS | data-objects.yaml: `owner_component: AC-RecepciaARezervacie` (DEC-11); port profilov je v tom istom komponente |
| V-16 | Service Realization a Application Usage | PASS | service-realization.yaml: BS-SpravaRezervacii ← BP-PrijatieRezervacie ← AS-VyhladavanieRezervacii (approved), AU: AS pripojená na AI-RecepcneRozhranie |
| V-17 | Stav ADR a otvorených otázok | PASS | ADR-002..006 Accepted; Requirement bez `open_questions`; nový ADR nevznikol |
| V-18 | Spustenie testov | PASS | `python -m unittest discover -s tests`: 175 testov OK |
| V-19 | Deployable Artifact a technológia | not applicable | deployment.yaml `not applicable`; DEC-8, ADR-004 |
| V-20 | Konzistencia approved openapi a approved mappingu | **FAIL** | mapping (`rules`, `negative`, `scenario_coverage`, `rule_coverage`) uvádza BR-024 a SC-099, ale `vyhladavanie-rezervacii.openapi.yaml` v `/rezervacie.get` má `x-business-rules: [BR-019..BR-023]` a `x-scenarios` bez SC-099 (rozdiel: SC-099). Schéma ani kódy sa nezmenili, ide iba o anotácie `x-*`. Approved contract AI nemení; úprava je na človeku |

## Poznámky
- Nulová hodnota `menoHosta` sa už nevracia; 503 pre porušenú integritu používa existujúcu odpoveď „Nedostupne“ (popis: služba dočasne nedostupná). Rozhodnutie je zapísané v DEC-17 a N7; popis odpovede contractu sa nezmenil.
- Znaky bez rozkladu (napr. „ł“) nie sú pokryté; spec ich nespomína (mimo scenárov).

## Decision required / ADR
DECISION REQUIRED k V-20 (nie je blokujúce):

Kontext: R-KomplexneVyhladavacieMoznosti, 0.6.0, vyhladavanie-rezervacii 0.1.0, BR-024, SC-099.
Čo specification neurčuje: či sa majú anotácie `x-business-rules` a `x-scenarios` approved openapi doplniť o BR-024 a SC-099 (zmena approved súboru), alebo stačí mapping s poznámkou N7.
Možnosti:
A. Nechať openapi nezmenené a v mappingu ponechať BR-024 a SC-099 (N7). Dôsledok: anotácie contractu a mappingu sa rozchádzajú.
B. Doplniť anotácie v openapi bez zmeny schémy a verzie. Dôsledok: zásah do approved súboru, ktorý schvaľuje človek.
Odporúčanie AI: bez odporúčania; ide o spôsob správy approved contractu.
Otázka pre človeka: Ktorá možnosť platí?
Kam zapísať rozhodnutie: Contract (approval).

ADR: žiadny nevznikol ani nebol zmenený.
