# VERIFY_CHANGE report 2 – R-IntegraciaBankovychVypisov

**Celkový výsledok: bez nálezu FAIL, s neoverenými bodmi (UNKNOWN).** Nálezy F-1 až F-4 z prvého reportu sú opravené.

## Pochopenie úlohy
Zopakovať overenie po zapracovaní ADR-009 a contractu 0.2.0. Overenie nemenilo specification, contract, code ani tests.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.9.0, architektonický baseline B-02, contract `parovanie-platieb` 0.2.0. Overený stav: pracovný strom nad commitom fa08378, zatiaľ necommitnutý.

Overoval ten istý AI nástroj, ktorý pripravil specification, contract aj code. Nejde o nezávislú kontrolu.

## Použité autoritatívne vstupy
manifest.yaml; contract, port, mapping a approval 0.2.0; requirements, business rules, quality requirements, US-018..020 a features; components, interactions, traceability; ADR-004, ADR-009.

V tomto behu boli znova otvorené B-01-solution-concept, B-02-application-usage, B-01-application-cooperation a B-01-application-structure.

## Spôsob overenia
Rovnaké skripty ako v prvom reporte, upravené pre druhé rozhranie, mimo repozitára. Mutácie boli doplnené o M24 (server ignoruje telo po častiach) a M25 (brána prepúšťa cudzie výnimky).

## Chýbajúce informácie alebo rozpory
- Model nezobrazuje väzbu Integračná brána – bankový systém.
- Application Usage: Platobný terminál *realizuje* Rozhranie terminálu; Application Structure kreslí medzi nimi šípku od rozhrania k terminálu. Na vystavenie služby to nemá vplyv.

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-IntegraciaBankovychVypisov"
  specification_baseline: "0.9.0"
  reason: "Overenie po ADR-009 a contracte 0.2.0"
  affected:
    goals: ["G-AutomatickeParovaniePlatieb"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-ParovaniePlatieb"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-IntegracnaBrana", "AC-PlatobnyTerminal", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["parovanie-platieb 0.2.0", "bankovy-system 0.2.0", "INT-014", "INT-015", "AI-RozhranieTerminalu"]
    data_objects: ["DO-BankovaTransakcia", "DO-UctovnyDoklad"]
    technology_elements: ["NODE-BankovySystem"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-009"]
    scenarios: ["SC-158..SC-179"]
    tests: ["test_parovanie_akceptacia", "test_parovanie_contract", "test_parovanie_domena_uloziste", "test_hranice"]
  open_questions: []
```

## Navrhovaný výstup
Iba tento report.

## Validation results

| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | YAML a Python syntax | PASS | 40 YAML a 56 Python súborov |
| V-02 | OpenAPI 3.1 a schémy portu | PASS | openapi-spec-validator, `check_schema` |
| V-03 | Cesty v manifeste | PASS | žiadna nechýba |
| V-04 | ID existujú, SC jedinečné | PASS | 55 ID, žiadne nedefinované |
| V-05 | Schválenie a verzie | PASS | approval `approved` 0.2.0, contract aj port 0.2.0 |
| V-06 | R → US → SC → test | PASS | 22 SC |
| V-07 | R → BR/QR → SC | PASS | 9 rules, 3 QR |
| V-08 | R → interakcia → operácia | PASS (bolo F-2) | INT-014 → 5 operácií, INT-015 → nacitatTransakcie |
| V-09 | Tagy v features | PASS s poznámkou | SC-172 a SC-174 nemajú tag @QR-019 |
| V-10 | Requirement, služba, komponent | PASS | Solution Concept: fakturácia realizuje Párovanie platieb |
| V-11 | Služba obsluhuje Vyúčtovanie a fakturáciu | PASS | Application Usage |
| V-12 | Služba cez Rozhranie terminálu | PASS | Application Usage; recepčné rozhranie vracia na tieto cesty 404 |
| V-13 | Platobný terminál je zložkou fakturácie | PASS | Application Cooperation; rozhranie je v balíku fakturácie |
| V-14 | Bankové výpisy cez Integračnú bránu | PASS (bolo F-1) | Solution Concept; `src/integracna_brana/` |
| V-15 | Väzba brána – banka | UNKNOWN | model ju nezobrazuje; rozhodnutie ADR-009 |
| V-16 | Component boundaries | PASS | brána importuje iba port fakturácie; v `src/` ju neimportuje nikto; `test_hranice` prešiel |
| V-17 | DO-BankovaTransakcia v modeli | UNKNOWN | element v modeli nie je |
| V-18 | Deployable Artifact | not applicable | DEC-20 |
| V-19 | Testy | PASS | 314 testov, 0 zlyhaní |
| V-20 | Odpovede voči OpenAPI | PASS | 165 odpovedí, 28 z 28 kombinácií, 0 chýb |
| V-21 | N7 aj pri tele po častiach | PASS (bolo F-3) | načítanie aj zrušenie vracia 400; chybná veľkosť časti 400 |
| V-22 | Zlyhanie banky je 503 | PASS | sonda s `TimeoutError` vrátila 503 |
| V-23 | Napojenie na skutočnú banku | UNKNOWN | adaptér neexistuje, iba náhrada |

### Scenáre a invarianty
SC-158..179: **PASS**. Zo 25 mutácií testy zachytili 24. M11, M18, M21 a M22, ktoré predtým prežili, sú zachytené (bolo F-4). Prežila iba M23 (poradie dvoch 404), ktoré contract kódom nerozlišuje. Sonda súbehu ručného a automatického párovania: 0 porušení zo 40.

## Poznámky bez vplyvu na výsledok
- Mena `eur` alebo ` EUR` sa berie ako iná mena a platba sa bez stopy ignoruje. Specification to neurčuje.
- data-objects.yaml pri DO-BankovaTransakcia stále hovorí „celý objekt je textový návrh“.
- ADR-008, ADR-009 a NODE-BankovySystem nemajú väzbu v traceability.
- AC-PlatobnyTerminal nemá vlastný záznam v components.yaml (schválený draft ho nežiadal).
- `spec/prompts/implement-change.md` a `verify-change.md` uvádzajú contract 0.1.0; sú to zadania, neupravovali sa.
- Ostatné Requirementy neboli proti views kontrolované.

## Traceability summary
G-AutomatickeParovaniePlatieb → R → US-018..020 → SC-158..179 → testy: úplné. R → BR-045..053, QR-018..020 → SC: úplné. R → INT-014/015 → operácie: úplné.

## Decision required / ADR
Žiadne nové rozhodnutie nie je potrebné.
