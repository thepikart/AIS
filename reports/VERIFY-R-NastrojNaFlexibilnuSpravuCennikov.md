# VERIFY_CHANGE report – R-NastrojNaFlexibilnuSpravuCennikov

## Pochopenie úlohy
Overiť implementáciu správy cenníkov bez zmeny specification, contractu, code, tests a rozhodnutí.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.7.0, architektonický baseline B-02. Overený stav: commit 166cc03 (IMPLEMENT_CHANGE); v pracovnom strome bola navyše zmena `spec/prompts/verify-change.md` (zadanie).

## Použité autoritatívne vstupy
Contract, mapping a approval `sprava-cennikov` 0.1.0; requirements.yaml (DEC-1..21), business-rules.yaml (BR-025..033), quality-requirements.yaml (QR-012..014), US-013..015 a features, traceability.yaml, lifecycles.yaml, ADR-002..006, deployment.yaml, architecture-context.yaml. Obrázky sa v tomto behu neotvárali; väzby z nich sú prevzaté z DESIGN_CONTRACT reportu a textového podkladu.

## Spôsob overenia
Skripty a pokusné kópie boli mimo repozitára. Nástroje (openapi-spec-validator 0.9.0, jsonschema 4.26.0) boli nainštalované iba do dočasného prostredia. Mutačná kontrola = do kópie code sa zámerne vloží chyba a sleduje sa, či ju testy `test_cennik*` zachytia.

## Chýbajúce informácie alebo rozpory
Blokujúce nie sú. Zistenia sú v tabuľkách a v časti Zistenia.

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-NastrojNaFlexibilnuSpravuCennikov"
  specification_baseline: "0.7.0"
  reason: "Overenie candidate code a tests"
  affected:
    goals: ["G-OptimalizaciaCienAVynosov"]
    actors_roles: ["ROLE-HotelovyManazer", "ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-NastavenieCennika", "BP-VyhodnotenieObsadenostiAVynosov"]
    business_services: ["BS-SpravaCien"]
    application_services: ["AS-SpravaCennikovAOptimalizaciaCien"]
    application_components: ["AC-ManazmentACenotvorba", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["sprava-cennikov 0.1.0", "INT-008", "INT-009"]
    data_objects: ["DO-CennikATarify"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004"]
    scenarios: ["SC-100..SC-127"]
    tests: ["test_cennik_akceptacia", "test_cennik_contract", "test_cennik_domena_uloziste", "test_hranice"]
  open_questions: []
```

## Navrhovaný výstup
Iba tento report.

## Validation results

### Syntax a IDs
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | YAML a Python syntax | PASS | 32 YAML a 37 Python súborov bez chyby |
| V-02 | Contract je platný OpenAPI 3.1 | PASS | openapi-spec-validator bez chyby |
| V-03 | Použité ID existujú | PASS | nevyriešené ostalo iba „LC-DO“, čo je skrátenie `LC-DO-CennikATarify` kontrolným výrazom; ID v lifecycles.yaml existuje |
| V-04 | ID scenárov sú jedinečné | PASS | žiadny duplicitný SC |
| V-05 | Requirement, rules, QR a features sú konzistentné | PASS | acceptance_scenarios = SC-100..127 = features; zoznamy scenárov BR-025..033 a QR-012..014 sa zhodujú s tagmi; všetky approved |
| V-06 | Mapping zodpovedá contractu | PASS | rules, QR, Data Objects a scenáre sa zhodujú pre všetkých 7 operácií |

### Traceability a architektúra
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-07 | Requirement → story → scenár → operácia | PASS | žiadna chýbajúca hrana |
| V-08 | Scenár → test | PASS | všetkých 28 má funkciu `test_scNNN_*`; explicitnú hranu v traceability.yaml má iba SC-100 (pozri Z-4) |
| V-09 | Service Realization a komponent | PASS | BS-SpravaCien → AS-SpravaCennikovAOptimalizaciaCien → AC-ManazmentACenotvorba v textových podkladoch a traceability |
| V-10 | Väzba služby na AI-RecepcneRozhranie v modeli | UNKNOWN | AU view ju nezobrazuje; existuje iba textový DEC-13 |
| V-11 | Component boundaries | PASS | nový balík importuje iba stdlib a seba; iné komponenty ho neimportujú; používa ho iba recepcne_rozhranie.py; test_hranice prešiel |
| V-12 | ADR a otvorené otázky | PASS | ADR-002..006 Accepted; approval `unresolved_decisions: []` |
| V-13 | Deployable Artifact, privacy | not applicable | deployment.yaml, DEC-21 |

### Zhoda code s contractom
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-14 | Cesty, metódy, operationId, dokumentované kódy | PASS | test_cennik_contract |
| V-15 | Odpovede zodpovedajú schémam | PASS | 15 odpovedí zo všetkých 7 operácií validovaných jsonschema, 0 chýb |
| V-16 | Požiadavky: code prijíma to isté čo schéma | PASS | 35 vstupov bez rozdielu (validované pythonovými regex pravidlami, nie ECMA) |
| V-17 | Iný Content-Type než application/json | UNKNOWN | POST s `text/plain` vracia 201; contract ani spec správanie neurčujú |
| V-18 | Contract sa od implementácie nemenil | PASS | od commitu a28e326 sa zmenilo iba meno schvaľovateľa (komentár a approval) |
| V-19 | Testy | PASS | 213 testov OK |

### Scenarios a invariants
| # | Kontrola | Správanie code | Zachytia testy porušenie? | Výsledok pokrytia |
|---|---|---|---|---|
| V-20 | SC-100..127 majú test | – | – | PASS |
| V-21 | BR-026 platnosť údajov | PASS (testy) | áno (od po do) | PASS |
| V-22 | BR-027 stavy | PASS (testy) | áno (zmazanie aktívneho) | PASS |
| V-23 | BR-028 posledná zmena | PASS (sonda s riadenými hodinami) | **nie**: úprava, aktivácia ani deaktivácia bez zmeny času | **FAIL** |
| V-24 | BR-029 bez prekrytia | PASS (testy) | áno (kontrola aj hraničný deň) | PASS |
| V-25 | BR-029 pri súbehu | PASS (kontrola a zápis sú pod jedným zámkom, `uloziste.upravit`) | **nie**: po odstránení zámku 3 z 3 behov prešli | **FAIL** |
| V-26 | BR-030 oprávnenia | PASS (testy) | áno | PASS |
| V-27 | BR-032 zoradenie | PASS (sonda, 201 cenníkov) | **nie**: bez zoradenia podľa `od` test prešiel (záchyt závisí od náhodného idCennika); druhý kľúč netestuje nič | **FAIL** |
| V-28 | Business význam potvrdený človekom | – | – | UNKNOWN |

Mutácie BR-025, BR-031, BR-033 a QR-012..014 sa nerobili; ich pokrytie je doložené iba existujúcimi testami.

## Zistenia
| ID | Závažnosť | Zistenie | ID v specification | Návrh (vykoná sa iba v inej úlohe) |
|---|---|---|---|---|
| Z-1 | stredná | SC-121 a SC-127 porovnávajú čas cez `>=`, deaktiváciu netestuje nič | BR-028, QR-014, SC-121, SC-127 | IMPLEMENT_CHANGE: riadené hodiny v testoch, ostré porovnanie, test deaktivácie |
| Z-2 | stredná | test zoradenia má 2 záznamy s rôznym `od`, náhodné ID ho môžu splniť aj bez zoradenia | BR-032, SC-122 | test s viacerými záznamami vrátane rovnakého `od` |
| Z-3 | nízka | test súbežnej aktivácie nevynúti prekrytie vlákien | BR-029 | test, ktorý pozdrží kontrolu vo vnútri zápisu |
| Z-4 | nízka | traceability.yaml má hranu scenár → test iba pre SC-100, ostatné sú len v texte `meaning` | SC-101..127 | doplniť hrany |
| Z-5 | nízka | US-013 uvádza BR-030, BR-033 a QR-012, ktoré žiadny jej scenár netaguje | US-013 | zosúladiť story alebo ponechať vedome |
| Z-6 | na rozhodnutie | cena nemá horný limit: `1e400` sa prijme a klient ju môže prečítať ako nekonečno; contract to neporušuje | BR-026, DEC-12 | ak treba limit: PREPARE_SPEC a zmena contractu |

## Traceability summary
G-OptimalizaciaCienAVynosov → R-NastrojNaFlexibilnuSpravuCennikov → US-013..015 → BR-025..033, QR-012..014 → SC-100..127 → `sprava-cennikov` (INT-008, INT-009) → AC-ManazmentACenotvorba → tests.

## Decision required / ADR
Žiadne DECISION REQUIRED. Z-6 je voliteľné business rozhodnutie. Nový ADR netreba.
