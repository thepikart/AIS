# VERIFY_CHANGE report 2 – R-AutomatickeVystavovanieFaktur

## Pochopenie úlohy
Znova overiť automatické vystavovanie faktúr po opravách, bez zmeny specification, contractu, code, tests a rozhodnutí.

## Režim a specification baseline
VERIFY_CHANGE, specification 0.8.0, architektonický baseline B-02, contract `fakturacia` 0.1.0. Spotrebovaný contract cenníkov je medzičasom `sprava-cennikov` 0.2.0.

Overený stav: commit b0fa2ca **a necommitnuté zmeny v pracovnom strome** (opravy Z-1..Z-8 a `sprava-cennikov` 0.2.0).

Contract, code, opravy aj toto overenie robil ten istý AI nástroj. Nejde o nezávislú kontrolu.

## Použité autoritatívne vstupy
spec/manifest.yaml; approved contracty `fakturacia` 0.1.0 (s internal interface, mappingom a approval) a `sprava-cennikov` 0.2.0; requirements.yaml (DEC-1..19, pre cenníky DEC-22), business-rules.yaml, quality-requirements.yaml, US-013, US-016, US-017 a features, data-objects.yaml, traceability.yaml, ADR-002..007.

Obrázky B-02-application-usage, B-02-service-realization, B-01-application-structure a B-01-application-cooperation boli otvorené pri predchádzajúcom overení; od commitu sa nezmenili.

## Spôsob overenia
Skripty, pokusné kópie a nástroje (openapi-spec-validator 0.9.0, jsonschema 4.26.0) boli mimo repozitára. Mutačná kontrola = do kópie code sa zámerne vloží chyba a sleduje sa, či ju testy zachytia.

## Chýbajúce informácie alebo rozpory
- SC-157 nemá väzbu na operáciu contractu (Z-9).
- Mapping `fakturacia` uvádza starú verziu spotrebovaného contractu (Z-10).
- Application Usage view nezobrazuje `AS-AutomatickaFakturacia` (V-12).

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-AutomatickeVystavovanieFaktur"
  specification_baseline: "0.8.0"
  reason: "Overenie po opravách a po sprava-cennikov 0.2.0"
  affected:
    goals: ["G-AutomatizaciaVyplnaniaUdajov"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik", "ROLE-HotelovyManazer"]
    business_processes: ["BP-VyuctovanieAFakturacia", "BP-NastavenieCennika"]
    business_services: ["BS-FakturaciaAZuctovanie", "BS-SpravaCien"]
    application_services: ["AS-AutomatickaFakturacia", "AS-SpravaCennikovAOptimalizaciaCien", "AS-SpravaRezervaciiACheckIn", "AS-SpravaSpotreby"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-ManazmentACenotvorba", "AC-EvidenciaSpotreby", "AC-RecepciaARezervacie", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["fakturacia 0.1.0", "fakturacia-zdroje 0.1.0", "sprava-cennikov 0.2.0", "INT-010", "INT-011", "INT-012", "INT-013"]
    data_objects: ["DO-UctovnyDoklad", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify", "DO-KonzumnyListok"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-007"]
    scenarios: ["SC-128..SC-155", "SC-157", "SC-156"]
    tests: ["test_fakturacia_*", "test_cennik_*", "test_hranice"]
  open_questions: []
```

## Navrhovaný výstup
Iba tento report.

## Validation results

### Syntax a IDs
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-01 | YAML a Python syntax | PASS | 36 YAML a 49 Python súborov bez chyby |
| V-02 | Contracty sú platný OpenAPI 3.1; schémy vnútorného rozhrania sú platné | PASS | `fakturacia`, `sprava-cennikov` 0.2.0 a `check_schema` bez chyby |
| V-03 | Cesty v manifeste existujú | PASS | žiadna chýbajúca |
| V-04 | Použité ID existujú, SC sú jedinečné | PASS | žiadne nedefinované ID, žiadny duplicitný SC |
| V-05 | acceptance_scenarios = features | PASS | faktúry 29 (SC-128..155, SC-157), cenníky 29 (SC-100..127, SC-156) |
| V-06 | Zoznamy scenárov pravidiel zodpovedajú tagom | PASS | 14 pravidiel bez rozdielu; BR-026 obsahuje SC-156 |
| V-07 | Mapping zodpovedá svojmu contractu | PASS | `fakturacia` 3 operácie, `sprava-cennikov` 7 operácií bez rozdielu |
| V-08 | Každý scenár s výsledkom na HTTP má operáciu | **FAIL** | SC-157 nie je v `x-scenarios` ani mappingu `fakturacia` a nemá hranu `fakturacia.vystavitFakturu → SC-157` (Z-9). SC-142 je zdôvodnene bez operácie |
| V-09 | Odkazy na verzie contractov sú aktuálne | **FAIL** | fakturacia.mapping.yaml: consumed `sprava-cennikov` 0.1.0, approved je 0.2.0 (Z-10) |

### Traceability a architektúra
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-10 | Requirement → story → pravidlo → scenár → test | PASS | 177 súvisiacich hrán; všetkých 29 scenárov má hranu na test aj funkciu `test_scNNN_*` |
| V-11 | Goal, actor, process, služby, Service Realization | PASS | SR view: Automatická fakturácia obsluhuje Vyúčtovanie a fakturácia, ktorý realizuje Fakturácia a zúčtovanie |
| V-12 | Application Usage view zobrazuje `AS-AutomatickaFakturacia` | **FAIL** | AU view zobrazuje pri procese iba Párovanie platieb; rozpor modelu, nie code |
| V-13 | Väzba služby na AI-RecepcneRozhranie v modeli | UNKNOWN | dokladá ju iba textový DEC-10 |
| V-14 | Component boundaries | PASS | AST: komponenty neimportujú iný komponent; spája ich iba `hotelova_aplikacia` (ADR-007) |
| V-15 | Závislosti fakturácie na troch zdrojoch v modeli | UNKNOWN | ACO a AST view ich nezobrazujú; iba components.yaml a ADR-007 |
| V-16 | Iba štandardná knižnica (ADR-004) | PASS | test_hranice a AST |
| V-17 | ADR | PASS | ADR-002..007 Accepted |
| V-18 | Deployable Artifact, reuse | not applicable | requirements.yaml scope_notes, deployment.yaml |

### Zhoda code s contractom
| # | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| V-19 | Zmeny approved contractov majú schválenie | PASS | `fakturacia` bez zmeny; `sprava-cennikov` 0.2.0 schválil používateľ (approval.yaml) |
| V-20 | Cesty, metódy, operationId, dokumentované kódy | PASS | contract testy |
| V-21 | Odpovede `fakturacia` zodpovedajú schémam | PASS | 24 odpovedí, všetkých 16 dvojíc operácia/kód, 0 chýb |
| V-22 | Code prijíma to isté čo schéma požiadavky | PASS | `fakturacia` 14 vstupov bez rozdielu; `cenaZaNoc` 16 vstupov bez rozdielu (hodnoty nad 1e9 posúdené priamo podľa `maximum`, validátor ich nespočíta) |
| V-23 | Zamietnutá cena nič neuloží ani nezmení | PASS | POST a PUT nad 100 000 EUR: 400, bez zápisu |
| V-24 | Extrémne hodnoty nespôsobia pád | PASS | `1e999999` v cenníku 400; na konzumnom lístku 409; už uložená taká tarifa 409 (SC-157) |
| V-25 | cisloFaktury zodpovedá vzoru | PASS s prijatým limitom | po 9999 v roku vznikne `2026-10000`; schválené ako N6 |
| V-26 | Výstupy INT-012 a INT-013 zodpovedajú schémam | PASS | 0 chýb po prevode názvov na camelCase |
| V-27 | Iný Content-Type než application/json | UNKNOWN | POST s `text/plain` vracia 201; správanie nie je určené |
| V-28 | Testy | PASS | 264 testov OK |

### Scenarios a invariants
Z 29 zmysluplných mutácií testy zachytili všetkých 29 (27 vo fakturácii, 2 v cenníkoch). Tridsiata (M08) nemení správanie, preto sa nepočíta.

| # | Kontrola | Správanie code | Zachytia testy porušenie? | Výsledok |
|---|---|---|---|---|
| V-29 | Všetky scenáre majú test | – | – | PASS |
| V-30 | BR-034 stav, jedna faktúra, súbeh | PASS | áno | PASS |
| V-31 | BR-035 noci, cenník, typ izby, limit tarify | PASS | áno | PASS |
| V-32 | BR-036 chýbajúci údaj, SC-135 | PASS (`detail` uvádza typ izby) | áno | PASS |
| V-33 | BR-037 obsah faktúry | PASS | mutované iba pole `vystavil`; polia overuje contract test | PASS |
| V-34 | BR-038 nemennosť a zdroje bez zmeny | PASS | nemutované; SC-141 a test_vystavenie_nemeni_zdroje | PASS |
| V-35 | BR-039, QR-015 oprávnenia | PASS | áno | PASS |
| V-36 | BR-040 číslovanie | PASS | áno | PASS |
| V-37 | BR-041 platnosť lístka a limity | PASS | áno | PASS |
| V-38 | BR-042 položky a poradie | PASS | áno | PASS |
| V-39 | BR-043 zoradenie | PASS | áno | PASS |
| V-40 | BR-044 poradie kontrol | PASS | áno | PASS |
| V-41 | QR-016, QR-017 | PASS | áno | PASS |
| V-42 | BR-026 limit ceny cenníka (SC-156) | PASS | áno, aj hranica 100 000 | PASS |
| V-43 | Business význam potvrdený človekom | – | – | UNKNOWN |

Ostatné pravidlá cenníkov sa v tomto behu nemutovali.

## Zistenia
Zistenia Z-1 až Z-8 z prvého reportu sú vyriešené.

| ID | Závažnosť | Zistenie | ID v specification | Návrh (vykoná sa iba v inej úlohe) |
|---|---|---|---|---|
| Z-9 | nízka | SC-157 nie je namapovaný na operáciu; code vracia dokumentovanú 409 | SC-157, `vystavitFakturu` | doplniť `x-scenarios`, mapping a hranu v traceability (mení approved súbory, treba súhlas) |
| Z-10 | nízka | mapping `fakturacia` uvádza `sprava-cennikov` 0.1.0 | INT-011 | upraviť na 0.2.0 (treba súhlas) |
| Z-11 | nízka | Application Usage view nezobrazuje službu fakturácie | AS-AutomatickaFakturacia | doplniť väzbu v Sparx EA a exportovať obrázok |

Poznámka: zapracovaný draft `DRAFT-sprava-cennikov-limit-ceny.md` odkazuje na už presunutý súbor v `proposed/`. Draft nie je vstupom.

## Traceability summary
G-AutomatizaciaVyplnaniaUdajov → R-AutomatickeVystavovanieFaktur → US-016, US-017 → BR-034..044, QR-015..017 → SC-128..155, SC-157 → tests. Väzba na contract `fakturacia` chýba iba pre SC-157 (a zámerne pre SC-142).

## Decision required / ADR
Žiadne DECISION REQUIRED a žiadny nový ADR. Z-9 a Z-10 potrebujú iba súhlas so zmenou approved súborov. Potvrdenie business významu (V-43) ostáva na človeku; limit množstva 10 000 bol zvolený AI a nebol výslovne potvrdený.
