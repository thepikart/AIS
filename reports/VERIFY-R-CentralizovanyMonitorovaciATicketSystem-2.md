# VERIFY_CHANGE report 2 – R-CentralizovanyMonitorovaciATicketSystem

Mode: VERIFY_CHANGE, specification baseline 0.12.0, architektonický baseline B-02.
Overený stav: commit `11890ed` **plus necommitnutá oprava F-1** (`src/monitorovaci_system/sluzby.py`, `tests/test_it_tickety_domena_uloziste.py`, implement report). Contracts `it-tickety` a `monitorovanie` 0.1.0 (commit `95346d6`).
Nadväzuje na VERIFY-R-CentralizovanyMonitorovaciATicketSystem.md. Specification, contract, code, tests ani rozhodnutia sa v tomto režime nemenili.

## Výsledok
**F-1 je opravený.** Otvorený ostáva iba drobný nález F-2, preto je kontrola 13 stále FAIL. Ostatné kontroly sú PASS, UNKNOWN alebo not applicable.

## Nálezy z predchádzajúceho reportu

### F-1 – opravený
- `POST /it-tickety` s `"popis":"\ud800"` vráti 400, nič sa neuloží a následný `GET` vráti 200.
- 22 023 generovaných tiel a ciest cez `spracuj`: odpoveď sa vždy dala zapísať, zamietnutá požiadavka nezmenila stav, žiadna výnimka.
- Testy `test_popis_so_surrogate_nic_neulozi` a `test_popis_s_parom_surrogate_je_platny`.

### F-2 (drobný) – trvá
- Code používa `str.strip()`, contract `pattern: '\S'`. Popis `U+FEFF` sa prijme (201), `U+001C` sa zamietne (400); ECMA regex by rozhodol opačne.
- Contract dialekt regexu neurčuje; praktický dopad je zanedbateľný. Neopravovalo sa.

## Kontroly

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax YAML v `spec` | PASS | 52 súborov sa načíta |
| 2 | Syntax Python v `src` a `tests` | PASS | 75 súborov prejde `ast.parse` |
| 3 | Contract voči schéme OpenAPI 3.1 | UNKNOWN | validátor nie je nainštalovaný |
| 4 | Použité ID existujú v specification | PASS | 37 ID, neznáme žiadne |
| 5 | Requirement → operácia → scenáre | PASS | 5 operácií; traceability.yaml zodpovedá mappingu |
| 6 | Story → scenár → test | PASS | SC-232..246 majú feature tag, test `test_sc*` a obe väzby |
| 7 | Rules a QR → scenáre | PASS | BR-066..073, QR-026, QR-027 zhodné v yaml, traceability a tagoch; `approved` |
| 8 | Component boundaries a dependencies | PASS | AST: `monitorovaci_system` importuje iba stdlib a seba; žiadny komponent ho neimportuje |
| 9 | Zhoda s views a ADR-012 | PASS | code sleduje presne dva ciele, ktoré TS-MonitoringSystemu obsluhuje (Technology Usage; views sa od reportu 1 nemenili) |
| 10 | Service Realization, Application Usage | not applicable | DEC-4, schválená výnimka |
| 11 | Cesty, operationId, stavové kódy | PASS | contract testy |
| 12 | Tvar odpovedí voči schémam | PASS | 8 odpovedí overených skriptom (201, 409, 200, 401, 403, 400, 404) |
| 13 | Správanie pri každom vstupe podľa contractu | **FAIL** (drobný) | F-2 |
| 14 | Autentifikácia a autorizácia (BR-066, QR-026) | PASS | 401 a 403 pre každú operáciu |
| 15 | BR-067 pre skutočné ciele | UNKNOWN | skutočná kontrola neexistuje (ADR-012). Ak funkcia `zistit_dostupnost` vyhodí výnimku namiesto `False`, nevznikne ticket ani pre druhý cieľ |
| 16 | BR-068 | PASS | kontrola a zápis pod jedným zámkom; test s 8 vláknami |
| 17 | BR-069 až BR-072 | PASS | SC-236, SC-238, SC-239, SC-241, SC-242; code iný prechod neumožňuje |
| 18 | BR-073 | PASS | prechod pod zámkom; SC-243 (201 a 409) |
| 19 | QR-027 | PASS | SC-246 (503, stav sa nezmení); F-1 sa nereprodukuje |
| 20 | Pokrytie scenárov | PASS | SC-232..246 majú akceptačný test |
| 21 | Celá testovacia sada | PASS | 422 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`) |
| 22 | Deployable Artifact vs. Deployment | not applicable | DEC-8, deployment.yaml |
| 23 | Stav ADR a otvorených otázok | PASS | ADR-012 Accepted; approval `unresolved_decisions: []` |
| 24 | Business význam potvrdený človekom | UNKNOWN | potvrdenie nie je zaznamenané |

## Poznámky mimo nálezov
- HTTP server: pri nezmyselne veľkej `Content-Length` alebo veľkosti časti (chunk) spojenie skončí bez odpovede (`OverflowError`); stav sa nezmení a server beží ďalej. Contract chyby prenosu neupravuje.
- Celá sada vypisuje `BrokenPipeError` z testu OTA rozhrania (`integracna_brana/rest_api.py`, R-RESTAPIRozhranie); testy prejdú. S týmto Requirementom to nesúvisí.
- Commit `11890ed` odstránil z `.gitignore` riadok `agent_replies/`; stále chýba.
- `HEAD` a `OPTIONS` vracajú 501; contract ich neuvádza.
