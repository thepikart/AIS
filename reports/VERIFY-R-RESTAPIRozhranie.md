# VERIFY_CHANGE report – R-RESTAPIRozhranie

Mode: VERIFY_CHANGE, specification baseline 0.10.0, B-02, contract `ota-rozhranie` 0.1.0, commit `dcc89e9`.
Specification, contract, code, tests ani rozhodnutia sa nemenili. Verifikáciu robil ten istý autor (AI), ktorý code písal; preto boli popri testoch spustené nezávislé sondy.

**Súhrn:** 1 FAIL (drobný, názov chyby vo vnútornom contracte), 4 UNKNOWN. Funkčná odchýlka od approved HTTP contractu sa nenašla.

## 1. Syntax

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| YAML v `spec/` | PASS | 44 súborov sa načíta (`yaml.safe_load`) |
| Python v `src/`, `tests/` | PASS | 61 súborov prejde `ast.parse` |
| Gherkin US-021..023 | PASS | každý z 34 scenárov má When a Then |
| OpenAPI dokument voči meta-schéme 3.1 | UNKNOWN | validátor nie je nainštalovaný |

## 2. IDs

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| Jedinečnosť SC, BR, QR, INT | PASS | žiadny duplicitný identifikátor |
| ID v mappingu existujú | PASS | obe operácie: žiadne chýbajúce ID |
| ID v súvisiacich traces existujú | PASS | 186 väzieb, žiadny nerozložený koniec |
| ADR-004, ADR-010 (Accepted), BS, LC, Goal | PASS | nájdené v specification |

## 3. Traceability

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| Requirement → US-021..023 → SC | PASS | zoznamy scenárov v `.md`, `.feature` a `traceability.yaml` sa zhodujú |
| `acceptance_scenarios` = scenáre vo features | PASS | 34 = 34 (SC-180..213) |
| BR-054..059, QR-021..023 ↔ tagy scenárov ↔ traces | PASS | bez rozdielu |
| Rule → test | PASS | väzby sú na úrovni súboru `tests/test_ota_akceptacia.py`, nie jednotlivého testu |
| Operácia → scenáre; mapping = `x-*` v OpenAPI | PASS | scenáre, rules, QR, Data Objects, interakcie a služby bez rozdielu |

## 4. Architektúra

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| Závislosti brány podľa `components.yaml` | PASS | `integracna_brana` importuje iba fakturáciu (ADR-009), recepciu a cenotvorbu (ADR-010) |
| Komponenty nezávisia od brány | PASS | `tests/test_hranice.py` |
| Brána nič neukladá | PASS | `rest_api.py` drží iba kľúče z konfigurácie |
| Vlastníctvo dát | PASS | rezerváciu a profil zapisuje AC-RecepciaARezervacie, cenníky číta AC-ManazmentACenotvorba |
| Service Realization AS-RESTAPISluzba | PASS | views Requirements Realization a Solution Concept; SR: obsluhuje Prijatie rezervácie |
| Application Usage: služba → Zverejnenie cien | UNKNOWN | views väzbu nezobrazujú; iba DEC-15 |
| Dependency brána → Manažment a cenotvorba vo views | UNKNOWN | views väzbu nezobrazujú; iba DEC-15 a ADR-010 |
| Zmena existujúceho testu hraníc | PASS | rozšírený iba o závislosti z ADR-010, obmedzené na `rest_api.py` |
| Deployable Artifact | not applicable | `deployment.yaml` (potvrdené), DEC-14 |
| Reuse (ABB, SBB) | not applicable | nič sa neprebralo, `reuse-catalog.yaml` |

## 5. Code voči contractu

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| Contract sa po schválení nezmenil | PASS | súbory `ota-*` menil iba commit `60b7816` |
| Cesty a operationId | PASS | contract testy |
| Odpovede voči schémam a Content-Type | PASS | sonda: 200, 201, 400, 401, 409 (oba dôvody), 503 pre obe operácie bez chyby schémy |
| Request schema voči správaniu | PASS | 120 variant; jediný rozdiel (`od` = 9999-12-31, 400) je správny, lebo `od` > `do` |
| Poradie 401, 400, duplicita, minulosť, prekrytie | PASS | SC-190, 191, 195; `test_konflikt_obsahu_predchadza_kontrole_minulosti` |
| Výstupy vnútorných volaní | PASS | polia zodpovedajú `ota-zdroje.interface.yaml` |
| **Názvy chýb vnútorných volaní** | **FAIL** | **F-1** |

### F-1 Chyba `ZdrojNedostupny` sa v kóde nevolá tak ako v contracte
- Dôkaz: `ota-zdroje.interface.yaml` riadky 51 a 85 uvádzajú `ZdrojNedostupny` pre INT-017 a INT-018. Kód vyvoláva `UlozisteRezervaciiNedostupne` a `UlozisteCennikovNedostupne`.
- Dopad: správanie je správne (503, nič sa neuloží, SC-196 a SC-203). Ide o zhodu názvu.
- Dotknuté: INT-017, INT-018, AC-RecepciaARezervacie, AC-ManazmentACenotvorba.

## 6. Scenarios a invariants

| Kontrola | Výsledok | Dôkaz |
|---|---|---|
| Test pre každý scenár SC-180..213 | PASS | `test_sc_180` až `test_sc_213` existujú |
| Celá sada | PASS | 365 testov, `py -m unittest discover -s tests` |
| BR-056, BR-057 pri súbehu | PASS | sonda: 200 kôl po 8 vlákien, vždy jedna rezervácia a jeden profil |
| BR-058, QR-022: pri 503 sa nič neuloží | PASS | SC-196, testy zlyhania profilu |
| QR-021: kľúč nie je v odpovedi ani v repozitári | PASS | SC-204; v repozitári sú iba testovacie kľúče |
| QR-023: bez osobných údajov v odpovedi | PASS | SC-181, test chybových odpovedí |
| Telo, ktoré nie je objekt, neznámy údaj, zlý typ (N4) | PASS | `test_ota_domena_uloziste.py`; vlastný scenár v specification nemajú |
| Rezervácia z OTA v existujúcich službách | PASS | sonda: vyhľadávanie, kalendár (aj neexistujúca izba), check-in a check-out fungujú |
| Ľudské potvrdenie business významu (DoD) | UNKNOWN | zatiaľ nezaznamenané |

SC-189 sám osebe súbeh spoľahlivo nevynúti; dôkazom BR-056 je sonda a zámok v úložisku.

## 7. Pozorovania mimo specification
Nie sú FAIL, lebo pravidlo na ne neexistuje. O prípadnej zmene rozhoduje človek.

| Č. | Pozorovanie | Dôkaz |
|---|---|---|
| O-1 | Brána číta telo požiadavky pred overením kľúča, bez limitu veľkosti a časového limitu. Neoverený volajúci tak môže obsadiť pamäť a vlákno. | sonda: `Content-Length` 1 GB bez tela ostane visieť; 20 MB bez kľúča sa celé prečíta a dostane 401 |
| O-2 | Dĺžka pobytu nemá hornú hranicu; `do` = 9999-12-31 sa prijme a izbu zablokuje. Zrušenie neexistuje (DEC-4). | sonda: 201 |
| O-3 | Pri opakovanom JSON kľúči platí posledná hodnota. | sonda: 201 |
| O-4 | HEAD a OPTIONS vracajú 501 bez problem-details. | sonda |
| O-5 | Neaktuálne texty: BP-PrijatieRezervacie má trigger a preconditions iba pre recepčného; poznámky v `actors-processes.yaml:137` a `data-objects.yaml:55` hovoria, že vznik rezervácie je mimo rozsahu (myslený je iný Requirement). | text súborov |
| O-6 | DESIGN_CONTRACT report uvádza, že rezervácia na neexistujúcu izbu sa nemusí zobraziť v kalendári. Zobrazí sa. | sonda; opravené už v IMPLEMENT-RESULT |

## Stav otvorených otázok a ADR
Contract nemá nerozhodnuté otázky (`unresolved_decisions: []`). ADR-010 je Accepted. Mimo tejto zmeny ostáva: zadanie rezervácie recepčným (DEC-24) a doplnenie dvoch väzieb do modelu (N-1).
