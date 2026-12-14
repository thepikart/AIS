# VERIFY_CHANGE report – R-PrepojenieSoStatnymPortalomEFaktur

Mode: VERIFY_CHANGE, specification baseline 0.11.0, architektonický baseline B-02, contract `e-faktury` 0.1.0, code z commitu 8e6b029.
Specification, contract, code, tests ani rozhodnutia sa nemenili. Overovala tá istá AI, ktorá code písala; nezávislú kontrolu to nenahrádza.

## Súhrn
| Výsledok | Počet |
|---|---|
| PASS | 14 |
| FAIL | 2 (F-1, F-2) |
| UNKNOWN | 3 |
| not applicable | 1 |

## Kontroly
| Č. | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax YAML a Python | PASS | 48 YAML v `spec/` sa načíta; 66 súborov `.py` v `src/` a `tests/` prejde `ast.parse` |
| 2 | Schéma OpenAPI 3.1 | UNKNOWN | `openapi_spec_validator` ani `jsonschema` nie sú nainštalované |
| 3 | Syntax Gherkin | UNKNOWN | parser nie je nainštalovaný; tagy SC sú jedinečné, scenáre US-024, US-025 majú akceptačné testy |
| 4 | Použité IDs existujú | PASS | 46 ID v contracte, stories, features a ADR-011, žiadne nedefinované |
| 5 | Traceability od Requirementu po test | PASS | G → R → US-024/025 → SC-219..231 → operácie → `test_efaktury_akceptacia.py`; každý SC má story, rule alebo QR, operáciu a test; 0 duplicít, 0 neznámych koncov |
| 6 | Rules v specification a traceability sa zhodujú | PASS | BR-060..065: `scenarios` = väzby = tagy vo features |
| 7 | Service Realization a obsluha procesu | PASS | SR view: Automatická fakturácia obsluhuje Vyúčtovanie a fakturáciu, proces realizuje Synchronizáciu s externými systémami; SC view: realizuje ju fakturácia |
| 8 | Väzba služby na Application Interface vo views | UNKNOWN | AU view nespája Automatickú fakturáciu s Rozhraním terminálu; väzbu nesú iba schválené DEC-4 a DEC-5 |
| 9 | Component boundaries a dependencies | PASS | `integracna_brana/e_faktury.py` importuje iba `fakturacia_a_uctovnictvo.porty`; fakturácia neimportuje iný komponent; zhoda s `allowed_dependencies`; `test_hranice.py` |
| 10 | HTTP zhoda s contractom | PASS | 2 operácie, 12 dokumentovaných kombinácií kódov, polia a typ obsahu (`test_efaktury_contract.py`); poradie 401, 403, 400, 404, 409 |
| 11 | Port statny-portal | PASS | správa má presne povinné polia; `vysledok` a `dovod` sa overujú (8 nečitateľných odpovedí → 503) |
| 12 | Zhoda s rozhodnutiami Requirementu | **FAIL** | F-1 |
| 13 | Správanie invariantov BR-038, BR-060..065 | PASS | akceptačné testy; obsah faktúry sa nemení, prijatá sa neposiela znova, pri súbehu jediné doručenie |
| 14 | Prechody LC-OdoslanieEFaktury | PASS | všetky štyri; Odmietnuta → Odmietnuta overené jednorazovou sondou (nový dôvod a čas sa uložia) |
| 15 | Pokrytie scenarios | PASS | SC-219..231, jeden test na scenár |
| 16 | Testy overujú celé invarianty a lifecycle | **FAIL** | F-2 |
| 17 | Testy prechádzajú | PASS | 392 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`) |
| 18 | Security a privacy (BR-064, QR-024) | PASS | portál dostane iba 8 polí, bez izby, rezervácie a vystaviteľa; bez role 401, iná alebo neznáma rola 403; v code nie sú prístupové údaje |
| 19 | ADR a otvorené otázky | PASS | ADR-011 Accepted; contract `unresolved_decisions: []`; specification položky majú stav approved |
| 20 | Deployable Artifact | not applicable | DEC-12, `deployment.yaml` |

## Nálezy

### F-1 Brána nevolá portál cez REST/HTTPS
- IDs: R-PrepojenieSoStatnymPortalomEFaktur DEC-8, INT-021, AC-IntegracnaBrana, ADR-011.
- Očakávané: DEC-8 „Brána volá portál synchrónne cez REST/HTTPS … prístupové údaje sú v konfigurácii“.
- Skutočnosť: `src/integracna_brana/e_faktury.py` volá `portal.odoslat(sprava)`; HTTP klient ani konfigurácia neexistujú (`config/` obsahuje iba `.gitkeep`).
- Súvislosť: ADR-011 protokol skutočného portálu neurčuje; uvedené aj v IMPLEMENT-RESULT.
- Rozhodne človek: A. do specification zapísať, že candidate code končí na porte s náhradou; B. po určení API portálu doplniť klienta a konfiguráciu.

### F-2 Testy neoverujú všetko
- IDs: BR-064, SC-230, LC-OdoslanieEFaktury.
- `test_sc230_obsah_e_faktury` porovnáva názvy polí, meno, obdobie a sumu; hodnoty `polozkyUbytovania`, `polozkySpotreby` a `vystaveneKedy` neporovnáva s faktúrou.
- Prechod Odmietnuta → Odmietnuta nemá test.
- Správanie je podľa sondy správne; ide o medzeru v testoch.

## Pozorovania (nie sú FAIL)
- O-1: `vystaveneKedy` ide na portál ako `2026-12-13T12:00:00+00:00`, faktúra ho vracia ako `…12:00:00.000Z`; ten istý čas, obe RFC 3339 UTC.
- O-2: sumy v porte sú `Decimal`; serializácia do JSON vznikne až so skutočným klientom.
- O-3: brána ignoruje polia navyše v odpovedi portálu; formát odpovede skutočného portálu contract neurčuje.
- O-4: PUT, DELETE a PATCH vracajú 405, ktoré contract neuvádza; rovnaká konvencia ako pri ostatných rozhraniach.
- O-5: bez časového limitu (N8) ostane faktúra pri visiacom volaní blokovaná s 409.
- O-6: in-memory úložisko: po reštarte sa stratí stav odoslania a číslovanie faktúr (DEC-13).
- O-7: `e-faktury.mapping.yaml` uvádza DEC-1..DEC-12; DEC-13 (technológia) pribudlo neskôr, správanie nemení.
- O-8: priorita Requirementu je prázdna; `implementation-context.yaml` ho neuvádza pri WP-IntegraciaFakturacie.

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-PrepojenieSoStatnymPortalomEFaktur"
  specification_baseline: "0.11.0"
  reason: "Overiť code a tests voči contractu e-faktury 0.1.0"
  affected:
    goals: ["G-EvidenciaFakturSFS"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-SynchronizaciaSExternymiSystemami"]
    application_services: ["AS-AutomatickaFakturacia"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-IntegracnaBrana"]
    interfaces_contracts: ["e-faktury 0.1.0", "statny-portal 0.1.0", "INT-019", "INT-020", "INT-021"]
    data_objects: ["DO-UctovnyDoklad", "DO-DanovyVykaz"]
    technology_elements: ["NODE-ServerPortaluEFaktur"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-011"]
    scenarios: ["SC-219..SC-231"]
    tests: ["test_efaktury_akceptacia", "test_efaktury_contract", "test_efaktury_domena_uloziste", "test_hranice"]
  open_questions: ["F-1"]
```
