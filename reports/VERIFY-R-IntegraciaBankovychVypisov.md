# VERIFY_CHANGE report – R-IntegraciaBankovychVypisov

**Celkový výsledok: nie je splnené.** Code zodpovedá approved contractu okrem jedného okrajového prípadu (F-3), ale schválený pohľad Solution Concept a ADR-008 si v napojení na bankové výpisy odporujú (F-1) a traceability a testy majú medzery (F-2, F-4).

## Pochopenie úlohy
Overiť implementáciu párovania platieb bez zmeny specification, contractu, code, tests a rozhodnutí.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.9.0, architektonický baseline B-02, contract `parovanie-platieb` 0.1.0. Overený stav: commit fa08378; v pracovnom strome bola navyše iba zmena `spec/prompts/verify-change.md` (zadanie).

Overoval ten istý AI nástroj, ktorý pripravil specification, contract aj code. Nejde o nezávislú kontrolu; výsledky sú preto doložené sondami a mutáciami.

## Použité autoritatívne vstupy
manifest.yaml; contract, port, mapping a approval `parovanie-platieb` 0.1.0; requirements.yaml (DEC-1..23), business-rules.yaml (BR-045..053), quality-requirements.yaml (QR-018..020), US-018..020 a features, data-objects, components, interactions, traceability, architecture-context, ADR-004, ADR-008.

Obrázky: B-01-solution-concept (otvorený v tomto behu). B-01-requirements-realization, B-02-service-realization, B-02-application-usage, B-01-application-structure, B-01-application-cooperation, B-01-technology a B-02-business-process-cooperation-01 boli otvorené v tej istej relácii pri predchádzajúcich režimoch.

## Spôsob overenia
Skripty, kópie a nástroje (openapi-spec-validator 0.9.0, openapi-schema-validator 0.9.0, jsonschema 4.26.0) boli v dočasnom adresári mimo repozitára. Mutácia = do kópie code sa zámerne vloží chyba a sleduje sa, či ju zachytia testy `test_parovanie*`.

## Chýbajúce informácie alebo rozpory
F-1 (model vs. ADR-008). Specification neurčuje veľkosť písmen a medzery v kóde meny (U-2).

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-IntegraciaBankovychVypisov"
  specification_baseline: "0.9.0"
  reason: "Overenie candidate code a tests"
  affected:
    goals: ["G-AutomatickeParovaniePlatieb"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-ParovaniePlatieb"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-HotelovaAplikacia", "AC-IntegracnaBrana (iba F-1)"]
    interfaces_contracts: ["parovanie-platieb 0.1.0", "bankovy-system 0.1.0", "INT-014", "INT-015"]
    data_objects: ["DO-BankovaTransakcia", "DO-UctovnyDoklad"]
    technology_elements: ["NODE-BankovySystem"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-008"]
    scenarios: ["SC-158..SC-179"]
    tests: ["test_parovanie_akceptacia", "test_parovanie_contract", "test_parovanie_domena_uloziste", "test_hranice"]
  open_questions: ["F-1"]
```

## Navrhovaný výstup
Iba tento report.

## Validation results

### Syntax a IDs
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | YAML a Python syntax | PASS | 40 YAML a 53 Python súborov bez chyby |
| V-02 | Contract je platný OpenAPI 3.1, schémy portu sú platné | PASS | openapi-spec-validator a `check_schema` bez chyby |
| V-03 | Cesty v manifeste existujú | PASS | žiadna nechýba |
| V-04 | Použité ID existujú, SC sú jedinečné | PASS | 54 ID, žiadne nedefinované, žiadny duplicitný SC |
| V-05 | Schválenie a verzie | PASS | approval `approved` 0.1.0, bez otvorených rozhodnutí; tri zahrnuté súbory existujú; rules a QR sú approved |

### Traceability
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-06 | R → US → SC → test | PASS | US-018..020; všetkých 22 SC má story aj test |
| V-07 | R → BR/QR → SC | PASS | 9 rules a 3 QR; väzby sa zhodujú so zoznamami scenárov |
| V-08 | R → interakcia → operácia contractu | **FAIL** (F-2) | do žiadnej z 5 operácií `parovanie-platieb.*` nevedie väzba |
| V-09 | Tagy v features zodpovedajú rules/QR | PASS s poznámkou | SC-172 a SC-174 sú v QR-019, ale nemajú tag @QR-019 |

### Architektúra
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-10 | Requirement realizuje AS-ParovaniePlatieb; poskytuje ju AC-FakturaciaAUctovnictvo | PASS | REQ a SC pohľad |
| V-11 | Služba obsluhuje BP-VyuctovanieAFakturacia | PASS | SR a AU pohľad |
| V-12 | Vystavenie služby cez AI-RecepcneRozhranie | UNKNOWN | AU ukazuje Rozhranie terminálu; recepčné rozhranie je iba textovo (DEC-6) |
| V-13 | Napojenie na bankové výpisy zodpovedá modelu | **FAIL** (F-1) | SC pohľad vs. ADR-008 a code |
| V-14 | Component boundaries v code | PASS | balík fakturácie neimportuje iné komponenty ani nič mimo štandardnej knižnice; importuje ho iba AC-HotelovaAplikacia; `test_hranice` prešiel |
| V-15 | DO-BankovaTransakcia v modeli | UNKNOWN | element v modeli nie je (textové rozhodnutie) |
| V-16 | Deployable Artifact | not applicable | DEC-20, deployment.yaml |

### Zhoda code s contractom
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-17 | Testy | PASS | 304 testov, 0 zlyhaní |
| V-18 | Odpovede voči OpenAPI schémam | PASS | 153 odpovedí bez chyby; pozorované všetky 28 z 28 kombinácií operácia a kód |
| V-19 | Odpovede mimo contractu | PASS s poznámkou | 405 a 404 pre neznámu metódu alebo cestu, ako pri ostatných contractoch |
| V-20 | N7: neprázdne telo je 400 | **FAIL** (F-3) | telo poslané po častiach (chunked) pri načítaní vráti 200 |
| V-21 | N3, N4, N5, N6 | PASS | testy domény; mutácie M02..M09 zachytené |
| V-22 | N8: identifikátor v ceste | PASS | `A/1 č` aj `..` sa dajú prečítať cez percent-encoding |
| V-23 | N9 a nedostupnosť s náhradou banky | PASS | 503, nič sa neuloží |
| V-24 | Správanie reálneho adaptéra pri chybe | UNKNOWN (U-1) | adaptér neexistuje |
| V-25 | Čítanie sa nezaznamenáva (QR-019) | PASS | v `src/` nie je logovanie; server log je vypnutý |

### Scenáre a invarianty
Všetkých 22 scenárov SC-158..179 má acceptance test a ten prešiel: **PASS**.

| Invariant / rule | Správanie | Schopnosť testov zachytiť porušenie |
|---|---|---|
| BR-045 jedinečnosť | PASS | PASS (M10) |
| BR-046 platnosť a rozsah | PASS | PASS (M02..M06) |
| BR-047 automatické párovanie | PASS | **FAIL**: M11 prežila, poradie podľa identifikátora pri rovnakom dátume (DEC-14) netestuje nič; sonda potvrdila, že code ho dodržiava |
| BR-048 iba novonačítané | PASS | PASS (SC-164) |
| BR-049 počty | PASS | PASS (M07) |
| BR-050 kardinalita | PASS (sekvenčne) | PASS (M13, M16) |
| BR-050 pri súbehu | PASS podľa code (spoločný zámok); sonda 0 porušení zo 40 | **UNKNOWN**: M21 a M22 (bez zámku) prežili |
| BR-051 zrušenie | PASS | PASS (M17) |
| BR-052 čítanie | PASS | PASS (M19) |
| BR-053 poradie kontrol | PASS | PASS (M01); M23 (poradie dvoch 404) prežila, contract ich kódom nerozlišuje |
| DEC-15 rola a čas poslednej zmeny | PASS podľa code | **FAIL**: M18 prežila, čas a rola po zrušení sa netestujú |

## Zistenia

### F-1 Model a ADR-008 si odporujú (vysoká závažnosť)
B-01-solution-concept (approved) zobrazuje väzbu z **Fakturácia a účtovníctvo** na **Integračnú bránu (API Gateway)** s popisom „bankové výpisy, e-faktúry“. architecture-context.yaml ju vedie ako `AC-FakturaciaAUctovnictvo Serving AC-IntegracnaBrana [SC]` a components.yaml ju spomína v model_notes. ADR-008 (Accepted), contract a code bankový systém napájajú priamo z AC-FakturaciaAUctovnictvo bez brány. ADR-008 sa odvoláva iba na ADR-05 a Technology view; túto väzbu neuvádza. Podľa AGENTS kap. 3 má approved model prednosť pred ADR.

Chyba vznikla pri predchádzajúcich režimoch: PREPARE_SPEC a DESIGN_CONTRACT pohľad Solution Concept neotvorili a report contractu uviedol, že blokujúca otázka nevznikla.

Pohľad neukazuje väzbu medzi bránou a bankovým systémom, takže z neho nevyplýva, ako presne má napojenie vyzerať.

### F-2 Chýbajúce väzby na operácie
traceability.yaml má väzby operácia → scenár, ale nie interakcia → operácia („Interakcia je realizovaná operáciou contractu.“), ktoré majú ostatné contracty (napr. INT-010 → fakturacia.vystavitFakturu). Od Requirementu sa preto nedá dostať k operácii. Chýba INT-014 → päť operácií a podľa potreby INT-015 → nacitatTransakcie.

### F-3 Telo posielané po častiach sa ignoruje (nízka závažnosť)
Server číta iba `Content-Length`. Pri `Transfer-Encoding: chunked` vidí prázdne telo, takže `POST /nacitania-transakcii` s telom `{}` vráti 200 namiesto 400 (N7, contract: „neprázdne telo je 400“). Zrušenie párovania ide rovnakou cestou (samostatne neoverené). Správanie servera je staršie a spoločné pre celé rozhranie.

### F-4 Medzery v testoch
M11 (DEC-14) a M18 (DEC-15) prežili. Súbeh (M21, M22) testy spoľahlivo nezachytia.

### Neoverené
- **U-1:** ak by adaptér banky vyhodil inú výnimku než `BankovySystemNedostupny` (sonda: `TimeoutError`), spojenie sa zatvorí bez odpovede namiesto 503. Budúci adaptér musí chyby previesť.
- **U-2:** mena `eur` alebo ` EUR` sa berie ako iná mena: platba sa bez stopy ignoruje a neráta sa. Specification veľkosť písmen ani medzery neurčuje.

### Poznámky bez vplyvu na výsledok
- data-objects.yaml pri DO-BankovaTransakcia (approved) stále hovorí „celý objekt je textový návrh“.
- ADR-008 a NODE-BankovySystem nemajú väzbu v traceability; ostatné ADR tiež nie.

## Traceability summary
G-AutomatickeParovaniePlatieb → R → US-018..020 → SC-158..179 → testy: úplné. R → BR-045..053, QR-018..020 → SC: úplné. R → INT-014 → operácie: prerušené (F-2).

## Decision required / ADR

DECISION REQUIRED

Kontext:
R-IntegraciaBankovychVypisov, 0.9.0 / B-02, AC-FakturaciaAUctovnictvo, AC-IntegracnaBrana, NODE-BankovySystem, ADR-008.

Čo specification neurčuje alebo v čom si odporuje:
Solution Concept vedie bankové výpisy cez Integračnú bránu, ale ADR-008 a implementácia ju nepoužívajú.

Možnosti:
A. Ponechať priamy port (ADR-008) a zapísať vedomú odchýlku od Solution Concept, prípadne upraviť model. Contract a code sa nemenia.
B. Viesť napojenie cez AC-IntegracnaBrana. Vyžaduje nové ADR, nový komponent a zmenu contractu portu a code.

Odporúčanie AI:
A. Contract HTTP sa nedotýka spôsobu napojenia a skutočný adaptér banky zatiaľ neexistuje. Ide o odporúčanie, nie rozhodnutie.

Otázka pre človeka:
Platí priamy port napriek väzbe na Integračnú bránu v Solution Concept?

Kam zapísať rozhodnutie:
ADR
