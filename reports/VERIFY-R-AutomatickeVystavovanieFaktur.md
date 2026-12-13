# VERIFY_CHANGE report – R-AutomatickeVystavovanieFaktur

## Pochopenie úlohy
Overiť implementáciu automatického vystavovania faktúr bez zmeny specification, contractu, code, tests a rozhodnutí.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.8.0, architektonický baseline B-02, contract `fakturacia` 0.1.0. Overený stav: commit b0fa2ca (IMPLEMENT_CHANGE); v pracovnom strome bola navyše zmena `spec/prompts/verify-change.md` (zadanie).

Overovanie robil ten istý AI nástroj, ktorý pripravil specification draft, contract aj code. Nejde o nezávislú kontrolu; výsledky sú preto doložené spustiteľnými sondami a mutáciami.

## Použité autoritatívne vstupy
spec/manifest.yaml; contract, internal interface, mapping a approval `fakturacia` 0.1.0; requirements.yaml (DEC-1..18), business-rules.yaml (BR-034..044), quality-requirements.yaml (QR-015..017), US-016, US-017 a features, data-objects.yaml, traceability.yaml, ADR-002..007, contract-design-profile.yaml.

Obrázky otvorené v tomto behu: B-02-application-usage, B-02-service-realization (B-02), B-01-application-structure, B-01-application-cooperation (B-01).

## Spôsob overenia
Skripty, pokusné kópie a nástroje (openapi-spec-validator 0.9.0, jsonschema 4.26.0) boli v dočasnom adresári mimo repozitára. Mutačná kontrola = do kópie code sa zámerne vloží chyba a sleduje sa, či ju zachytia testy `test_fakturacia*`.

## Chýbajúce informácie alebo rozpory
- Specification neurčuje horný limit ceny (pozri Z-1, Decision required).
- Application Usage view nezobrazuje `AS-AutomatickaFakturacia` (V-12).
- DO-ZaznamRezervacie má `typIzby` `required: true`, ale SC-136 a INT-012 počítajú s rezerváciou bez typu izby (Z-8).

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-AutomatickeVystavovanieFaktur"
  specification_baseline: "0.8.0"
  reason: "Overenie candidate code a tests"
  affected:
    goals: ["G-AutomatizaciaVyplnaniaUdajov"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-AutomatickaFakturacia", "AS-SpravaCennikovAOptimalizaciaCien", "AS-SpravaRezervaciiACheckIn", "AS-SpravaSpotreby"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-EvidenciaSpotreby", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["fakturacia 0.1.0", "fakturacia-zdroje 0.1.0", "INT-010", "INT-011", "INT-012", "INT-013"]
    data_objects: ["DO-UctovnyDoklad", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify", "DO-KonzumnyListok"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-007"]
    scenarios: ["SC-128..SC-155"]
    tests: ["test_fakturacia_akceptacia", "test_fakturacia_contract", "test_fakturacia_domena_uloziste", "test_hranice"]
  open_questions: ["Horný limit ceny (Z-1)"]
```

## Navrhovaný výstup
Iba tento report.

## Validation results

### Syntax a IDs
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | YAML a Python syntax | PASS | 36 YAML a 49 Python súborov bez chyby |
| V-02 | Contract je platný OpenAPI 3.1; schémy vnútorného rozhrania sú platné | PASS | openapi-spec-validator a `check_schema` bez chyby |
| V-03 | Cesty v manifeste existujú | PASS | žiadna chýbajúca |
| V-04 | Použité ID existujú, SC sú jedinečné | PASS | žiadne nedefinované ID, žiadny duplicitný SC |
| V-05 | acceptance_scenarios = features; rules a QR sú approved | PASS | SC-128..155 (28), 14 pravidiel |
| V-06 | Zoznamy scenárov pravidiel zodpovedajú tagom vo features | **FAIL** | QR-016 uvádza SC-145 a SC-146, žiadny z nich nemá tag `@QR-016`; US-017 QR-016 deklaruje (Z-6). Ostatných 13 pravidiel sa zhoduje |
| V-07 | Mapping zodpovedá contractu | PASS | rules, QR, Data Objects, interakcie a scenáre sa zhodujú pre všetky 3 operácie; SC-142 je zdôvodnene bez operácie |

### Traceability a architektúra
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-08 | Requirement → story → scenár → operácia | PASS | 147 súvisiacich hrán; každé pravidlo, story a scenár má aspoň jednu |
| V-09 | Scenár → test | PASS | všetkých 28 má funkciu `test_scNNN_*`; hranu v traceability.yaml má iba SC-128 (Z-7) |
| V-10 | Goal, actor, process, Business a Application Service, Component | PASS | SR view: ROLE účtovník → Vyúčtovanie a fakturácia → Fakturácia a zúčtovanie |
| V-11 | Service Realization | PASS | SR view: Automatická fakturácia obsluhuje Vyúčtovanie a fakturácia, ktorý realizuje Fakturácia a zúčtovanie |
| V-12 | Application Usage view zobrazuje `AS-AutomatickaFakturacia` | **FAIL** | AU view zobrazuje pri procese iba Párovanie platieb. Väzbu služby na proces dokladá SR view; väzbu na Recepčné rozhranie iba textový DEC-10. Známe a uvedené v mappingu; rozpor modelu, nie code |
| V-13 | Väzba služby na AI-RecepcneRozhranie v modeli | UNKNOWN | žiadny otvorený view ju nezobrazuje |
| V-14 | Component boundaries | PASS | AST: balíky komponentov neimportujú iný komponent; iné komponenty spája iba `hotelova_aplikacia` cez adaptéry (ADR-007); test_hranice prešiel |
| V-15 | Závislosti fakturácie na troch zdrojoch v modeli | UNKNOWN | ACO a AST view ich nezobrazujú; dokladá ich iba components.yaml a ADR-007 |
| V-16 | Iba štandardná knižnica (ADR-004) | PASS | AST kontrola |
| V-17 | ADR a otvorené otázky contractu | PASS | ADR-002..007 Accepted; approval `unresolved_decisions: []` |
| V-18 | Deployable Artifact, reuse | not applicable | requirements.yaml scope_notes (potvrdené 2026-12-13), deployment.yaml |

### Zhoda code s contractom
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-19 | Approved contract sa od schválenia nemenil | PASS | jediný commit 79b69f3; diff contracts, requirements, application, architecture, stories, business od neho je prázdny |
| V-20 | Cesty, metódy, operationId, dokumentované kódy | PASS | test_fakturacia_contract |
| V-21 | Bežné odpovede zodpovedajú schémam | PASS | 24 odpovedí cez HTTP server, všetkých 16 dvojíc operácia/kód, 0 chýb |
| V-22 | Code prijíma to isté čo schéma požiadavky | PASS | 14 vstupov bez rozdielu |
| V-23 | Sumy sú presné | PASS pre bežné hodnoty | 80,1 + 2×60,05 + 3×0,1 + 0,2 = 200,70; od rádovo 1e26 sa zaokrúhľuje (súčasť Z-1) |
| V-24 | Každá požiadavka dostane dokumentovanú odpoveď | **FAIL** | tarifa `1e999999` prijatá cez `POST /cenniky` + pobyt 30 nocí: `POST /faktury` uloží faktúru a spadne bez odpovede; `GET /faktury` potom nevracia nič (Z-1) |
| V-25 | cisloFaktury zodpovedá vzoru | PASS s prijatým limitom | po 9999 v roku vznikne `2026-10000` mimo vzoru; schválené ako N6 |
| V-26 | Výstupy INT-012 a INT-013 zodpovedajú schémam | PASS | po prevode názvov na camelCase 0 chýb; názvy operácií a chýb sa v Pythone líšia (`precitat`, `None` namiesto `RezervaciaNeexistuje`) |
| V-27 | Iný Content-Type než application/json | UNKNOWN | POST s `text/plain` vracia 201; contract ani spec správanie neurčujú |
| V-28 | Testy | PASS | 257 testov OK |

### Scenarios a invariants
„Zachytia testy“ = výsledok mutácie. Z 24 zmysluplných mutácií testy zachytili 19.

| # | Kontrola | Správanie code | Zachytia testy porušenie? | Výsledok pokrytia |
|---|---|---|---|---|
| V-29 | SC-128..155 majú test | – | – | PASS |
| V-30 | BR-034 stav a jedna faktúra | PASS | áno | PASS |
| V-31 | BR-034 pri súbehu (SC-140) | PASS (kontrola a zápis pod jedným zámkom, čítanie kódu) | **nie**: po odstránení zámku testy prešli | **FAIL** (Z-2) |
| V-32 | BR-035 noci, stav cenníka, typ izby | PASS | áno | PASS |
| V-33 | BR-036 chýbajúci údaj | PASS | áno | PASS |
| V-34 | SC-135 „chýba cena pre typ izby“ | odpoveď uvádza `cenaZaNoc` a deň, nie typ izby; je zhodná s prípadom bez cenníka | test overuje iba `cenaZaNoc` | UNKNOWN (Z-5) |
| V-35 | BR-038 nemennosť a zdroje bez zmeny | PASS (SC-141; sonda: zdroje po vystavení nezmenené) | nemutované; SC-141 overuje neskoršie zmeny, nezmenenosť zdrojov pri vystavení netestuje žiadny test | PASS |
| V-36 | BR-039, QR-015 oprávnenia | PASS | áno | PASS |
| V-37 | BR-040 číslovanie | PASS | áno | PASS |
| V-38 | BR-041 platnosť lístka | PASS | áno | PASS |
| V-39 | BR-042 poradie položiek spotreby (N4) | PASS (sonda) | **nie**: otočené poradie prešlo | **FAIL** (Z-4) |
| V-40 | BR-043 zoradenie zoznamu | PASS (sonda: 4 faktúry, aj s rovnakým časom) | **nie**: bez zoradenia aj bez druhého kľúča testy prešli | **FAIL** (Z-3) |
| V-41 | BR-044 poradie kontrol | PASS | áno | PASS |
| V-42 | QR-016 iba meno hosťa | PASS | áno (pole navyše) | PASS |
| V-43 | QR-017 bez automatického opakovania | PASS (čítanie kódu: jedno volanie na zdroj) | **nie**: pridané opakovanie prešlo | **FAIL** (Z-4) |
| V-44 | Business význam potvrdený človekom | – | – | UNKNOWN |

Mutácie BR-037 sa obmedzili na pole `vystavil`.

## Zistenia
| ID | Závažnosť | Zistenie | ID v specification | Návrh (vykoná sa iba v inej úlohe) |
|---|---|---|---|---|
| Z-1 | stredná | Extrémne veľká cena spôsobí pretečenie pri výpočte sumy až po uložení faktúry. Klient nedostane odpoveď, číslo je spotrebované, rezervácia má faktúru (ďalší pokus 409) a zoznam faktúr zlyháva do reštartu. Dosiahnuteľné cez schválené API cenníkov rolou manažéra; rovnako pri extrémnej cene na konzumnom lístku | BR-026, BR-036, BR-041, QR-017 | rozhodnutie o limite (nižšie); v IMPLEMENT_CHANGE vypočítať sumy pred uložením |
| Z-2 | nízka | test súbežného vystavenia nevynúti prekrytie vlákien | BR-034, SC-140 | test, ktorý pozdrží kontrolu vo vnútri zápisu |
| Z-3 | stredná | SC-152 vystaví faktúry v poradí, ktoré zodpovedá očakávanému aj bez zoradenia; druhý kľúč netestuje nič | BR-043, SC-152 | vystaviť s klesajúcim časom a pridať rovnaký čas |
| Z-4 | nízka | poradie položiek spotreby a zákaz opakovania netestuje nič (testy majú jeden lístok) | BR-042, N4, QR-017 | test s viacerými lístkami; počítadlo volaní zdroja |
| Z-5 | na rozhodnutie | pri chýbajúcej tarife sa actor nedozvie, pre ktorý typ izby cena chýba | BR-036, SC-135 | ak Then vyžaduje typ: doplniť ho do `detail` (bez zmeny contractu) |
| Z-6 | nízka | QR-016 a tagy vo features si nezodpovedajú | QR-016, SC-145, SC-146 | PREPARE_SPEC: doplniť tagy alebo upraviť zoznam |
| Z-7 | nízka | traceability.yaml má hranu scenár → test iba pre SC-128 | SC-129..155 | doplniť hrany |
| Z-8 | nízka | `typIzby` je v DO-ZaznamRezervacie povinný, v code a INT-012 môže chýbať (kvôli SC-136) | DO-ZaznamRezervacie, SC-136 | PREPARE_SPEC: poznámka alebo úprava povinnosti |

## Traceability summary
G-AutomatizaciaVyplnaniaUdajov → R-AutomatickeVystavovanieFaktur → US-016, US-017 → BR-034..044, QR-015..017 → SC-128..155 → `fakturacia` (INT-010), `fakturacia-zdroje` (INT-012, INT-013), `sprava-cennikov` (INT-011) → AC-FakturaciaAUctovnictvo → tests.

## Decision required / ADR

DECISION REQUIRED (iba pre opravu Z-1; ostatné výsledky na ňom nezávisia)

Kontext:
R-AutomatickeVystavovanieFaktur, baseline 0.8.0, BR-026, BR-041, DO-CennikATarify, DO-KonzumnyListok.

Čo specification neurčuje:
Nie je určená najvyššia prípustná cena za noc a jednotková cena ani množstvo spotreby.

Možnosti:
A. Určiť limit v specification a contractoch: chyba sa zastaví už pri zadaní cenníka; vyžaduje PREPARE_SPEC a zmenu dvoch approved contractov.
B. Bez limitu v cenníku; fakturácia zamietne nespočítateľnú alebo nepresnú sumu ako `Neplatny` (409): contract sa nemení, ale pojem „neplatná cena“ sa rozšíri.

Odporúčanie AI:
A, lebo odstráni aj zaokrúhľovanie a nečitateľné hodnoty u klienta. Výpočet súm pred uložením faktúry treba opraviť v oboch možnostiach.

Otázka pre človeka:
Má mať cena a množstvo horný limit, a ak áno, aký?

Kam zapísať rozhodnutie:
Rule (BR-026, BR-041) a Contract.

Nový ADR netreba.
