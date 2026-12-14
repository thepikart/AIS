# IMPLEMENT_CHANGE plán – R-RESTAPIRozhranie

Mode: IMPLEMENT_CHANGE, specification baseline 0.10.0, architektonický baseline B-02.

## Overenie vstupov
- Approved contract `ota-rozhranie` 0.1.0 (ota-rozhranie.approval.yaml, `unresolved_decisions: []`): HTTP contract, vnútorné volania, mapping s N1..N6.
- Requirement (DEC-1..25), BR-054..059, QR-021..023, SC-180..213: approved. ADR-010: Accepted.
- Technológia podľa ADR-004 (Python, štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable.

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-RESTAPIRozhranie"
  specification_baseline: "0.10.0"
  reason: "Candidate code a tests pre INT-016 až INT-018 (contract ota-rozhranie 0.1.0)"
  affected:
    goals: ["G-IntegraciaSExternymiRozhraniami"]
    actors_roles: ["ACT-OTA"]
    business_processes: ["BP-PrijatieRezervacie", "BP-ZverejnenieCien"]
    business_services: ["BS-SynchronizaciaSExternymiSystemami"]
    application_services: ["AS-RESTAPISluzba", "AS-SpravaRezervaciiACheckIn", "AS-SpravaCennikovAOptimalizaciaCien"]
    application_components: ["AC-IntegracnaBrana", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba"]
    interfaces_contracts: ["ota-rozhranie 0.1.0", "ota-zdroje 0.1.0", "INT-016", "INT-017", "INT-018"]
    data_objects: ["DO-ExternaObjednavka", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify (iba čítanie)"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-010"]
    scenarios: ["SC-180..SC-213"]
    tests: ["nové: test_ota_akceptacia, test_ota_contract, test_ota_domena_uloziste"]
  open_questions: []
```

## Architektonická kontrola
- Application Structure: DO-ZaznamRezervacie a DO-ProfilHosta patria AC-RecepciaARezervacie, DO-CennikATarify patrí AC-ManazmentACenotvorba. Brána nič neukladá.
- Cooperation a dependencies: brána závisí od AC-RecepciaARezervacie a AC-ManazmentACenotvorba (components.yaml, ADR-010). Žiadny komponent nezávisí od brány, preto má brána vlastný HTTP server a AC-HotelovaAplikacia ju nepripája.
- Usage / Service Realization: AS-RESTAPISluzba poskytuje AC-IntegracnaBrana; Application Interface model neurčuje.

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/integracna_brana/rest_api.py` | nový: dve HTTP operácie, API kľúč, chyby, HTTP server |
| `src/recepcia_a_rezervacie/prijem_objednavok.py` | nový: vytvoritRezervaciuZObjednavky (BR-055..058) |
| `src/recepcia_a_rezervacie/domena.py` | pole kanál, číslo objednávky, čas prijatia |
| `src/recepcia_a_rezervacie/uloziste.py` | atomické prijatie (duplicita, prekrytie, zápis) |
| `src/manazment_a_cenotvorba/sluzby.py` | čítanie aktívnych cenníkov bez roly (INT-018) |
| `tests/podpora.py` | brána nad rovnakými úložiskami, API kľúče |
| `tests/test_ota_*.py` | scenáre SC-180..213, contract, hraničné prípady |
| `tests/test_hranice.py` | test brány rozšíriť o závislosti z ADR-010 |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |
| `reports/IMPLEMENT-RESULT-R-RESTAPIRozhranie.md` | výsledok a quality gates |

Nemením: approved contracts, `components.yaml`, `hotelova_aplikacia`, existujúce operácie.

API kľúče (DEC-25) dostane brána ako parameter pri spustení. Repozitár nemá spúšťací program ani produkčnú konfiguráciu, preto nevzniká; testy používajú testovacie kľúče.

## ADR
Nový ADR nie je potrebný.
