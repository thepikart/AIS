# VERIFY_CHANGE report 2 – R-PrepojenieSoStatnymPortalomEFaktur

Mode: VERIFY_CHANGE, specification baseline 0.11.0, architektonický baseline B-02, contract `e-faktury` 0.1.0.
Overený stav: commit 8e6b029 a necommitnuté zmeny po prvom reporte (DEC-14 v `requirements.yaml`, doplnené testy, poznámka v IMPLEMENT-RESULT; `src/` a contract sa nezmenili).
Specification, contract, code, tests ani rozhodnutia sa týmto overením nemenili. Overovala tá istá AI, ktorá code, testy a opravy písala; nezávislú kontrolu to nenahrádza.

## Súhrn
| Výsledok | Počet | Prvý report |
|---|---|---|
| PASS | 16 | 14 |
| FAIL | 0 | 2 |
| UNKNOWN | 3 | 3 |
| not applicable | 1 | 1 |

Oba nálezy prvého reportu (F-1, F-2) sú uzavreté. Nový FAIL nevznikol.

## Kontroly
| Č. | Kontrola | Výsledok | Dôkaz |
|---|---|---|---|
| 1 | Syntax YAML a Python | PASS | 48 YAML v `spec/` sa načíta; 66 súborov `.py` v `src/` a `tests/` prejde `ast.parse` |
| 2 | Schéma OpenAPI 3.1 | UNKNOWN | `openapi_spec_validator` ani `jsonschema` nie sú nainštalované; overené iba, že všetky `$ref` sa dajú vyhľadať |
| 3 | Syntax Gherkin | UNKNOWN | parser `gherkin` nie je nainštalovaný; tagy SC sú jedinečné |
| 4 | Použité IDs existujú | PASS | 46 ID v contracte, stories, features a ADR-011, žiadne nedefinované |
| 5 | Traceability od Requirementu po test | PASS | G → R → US-024/025 → SC-219..231 → operácie → `test_efaktury_akceptacia.py`; každý SC má story, rule alebo QR, operáciu a test; 0 duplicít; 74 väzieb zmeny bez neznámych koncov |
| 6 | Rules v specification a traceability sa zhodujú | PASS | BR-060..065: `scenarios` sa zhodujú s väzbami a tagmi vo features; contract a mapping majú rovnaké scenáre, rules a QR pre obe operácie |
| 7 | Service Realization a obsluha procesu | PASS | SR view B-02: Automatická fakturácia obsluhuje Vyúčtovanie a fakturáciu; proces realizuje Synchronizáciu s externými systémami |
| 8 | Väzba služby na Application Interface vo views | UNKNOWN | AU view B-02 Automatickú fakturáciu nezobrazuje; s Rozhraním terminálu spája iba Párovanie platieb. Väzbu nesú schválené DEC-4 a DEC-5 |
| 9 | Component boundaries a dependencies | PASS | `integracna_brana/e_faktury.py` importuje iba `fakturacia_a_uctovnictvo.porty`; fakturácia neimportuje iný komponent; `test_hranice.py` prešiel |
| 10 | HTTP zhoda s contractom | PASS | 2 operácie, 12 dokumentovaných kombinácií kódov (`test_efaktury_contract.py`) |
| 11 | Port statny-portal | PASS | správa má presne povinné polia; nečitateľné odpovede vedú na 503 |
| 12 | Zhoda s rozhodnutiami Requirementu | PASS (predtým FAIL) | DEC-14: candidate code končí v AC-IntegracnaBrana na rozhraní s náhradou, bez HTTP klienta a konfigurácie; `src/integracna_brana/e_faktury.py` volá `portal.odoslat(sprava)` |
| 13 | Správanie invariantov BR-038, BR-060..065 | PASS | akceptačné testy: obsah faktúry sa nemení, prijatá sa neposiela znova, pri súbehu jediné doručenie |
| 14 | Prechody LC-OdoslanieEFaktury | PASS | všetky štyri majú test vrátane Odmietnuta → Odmietnuta (`test_opakovane_odmietnutie_ulozi_novy_dovod_a_cas`) |
| 15 | Pokrytie scenarios | PASS | SC-219..231, test pre každý scenár |
| 16 | Testy overujú celé invarianty a lifecycle | PASS (predtým FAIL) | 6 dočasných zmien správania v pamäti, testy zachytili všetky (pozri nižšie) |
| 17 | Testy prechádzajú | PASS | 393 testov, 0 zlyhaní (`py -B -m unittest discover -s tests`) |
| 18 | Security a privacy (BR-064, QR-024) | PASS | portál dostane iba 8 polí; bez role 401, recepčný a manažér 403 (`test_sc221`), neznáma rola 403 (jednorazová sonda); v code nie sú prístupové údaje |
| 19 | ADR a otvorené otázky | PASS | ADR-011 Accepted; contract `unresolved_decisions: []`; Requirement approved |
| 20 | Deployable Artifact | not applicable | DEC-12, `deployment.yaml` |

### Dôkaz ku kontrole 16
Zmeny sa robili iba za behu, súbory sa neupravovali.

| Dočasná chyba | Test | Výsledok |
|---|---|---|
| iné `cisloFaktury` v správe pre portál | `test_sc230_obsah_e_faktury` | zachytená |
| iná cena v `polozkyUbytovania` | `test_sc230_obsah_e_faktury` | zachytená |
| prázdne `polozkySpotreby` | `test_sc230_obsah_e_faktury` | zachytená |
| iná `sumaSpolu` | `test_sc230_obsah_e_faktury` | zachytená |
| `vystaveneKedy` posunuté o hodinu | `test_sc230_obsah_e_faktury` | zachytená |
| druhé odmietnutie neprepíše prvé | `test_opakovane_odmietnutie_ulozi_novy_dovod_a_cas` | zachytená |

## Pozorovania (nie sú FAIL)
- O-1: `vystaveneKedy` ide na portál ako `2026-12-13T12:00:00+00:00`, faktúra ho vracia ako `…12:00:00.000Z`; ten istý čas, obe RFC 3339 UTC.
- O-2: sumy v porte sú `Decimal`; serializácia do JSON vznikne až so skutočným klientom.
- O-3: brána ignoruje polia navyše v odpovedi portálu; formát odpovede skutočného portálu contract neurčuje.
- O-4: PUT, DELETE a PATCH vracajú 405, ktoré contract neuvádza; rovnaká konvencia ako pri ostatných rozhraniach.
- O-5: bez časového limitu (N8) ostane faktúra pri visiacom volaní blokovaná s 409.
- O-6: in-memory úložisko: po reštarte sa stratí stav odoslania a číslovanie faktúr (DEC-13).
- O-7: `e-faktury.mapping.yaml` uvádza DEC-1..DEC-12; DEC-13 a DEC-14 pribudli neskôr, contract sa nimi nemení.
- O-8: priorita Requirementu je prázdna; `implementation-context.yaml` Requirement neuvádza.
- O-9: ADR-011, INT-021 a `statny-portal.interface.yaml` hovoria o REST/HTTPS a prístupových údajoch v konfigurácii bez odkazu na DEC-14. Opisujú cieľový stav; rozsah candidate code určuje DEC-14.
- O-10: v `src/` nie je vstupný bod aplikácie; rozhrania spájajú iba testy.

## Impact analysis
```yaml
change:
  mode: "VERIFY_CHANGE"
  requirement: "R-PrepojenieSoStatnymPortalomEFaktur"
  specification_baseline: "0.11.0"
  reason: "Overiť code a tests voči contractu e-faktury 0.1.0 po uzavretí F-1 a F-2"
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
  open_questions: []
```
