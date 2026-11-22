# IMPLEMENT_CHANGE plán – R-RealTimeAktualizaciaUloh

Mode: IMPLEMENT_CHANGE, specification baseline 0.3.0, architektonický baseline B-01.
Approved contract: `spec/contracts/approved/servisne-tickety.openapi.yaml` 0.1.1 (`approval.yaml`: approved, Adriana, `unresolved_decisions: []`). Podľa DEC-5 (B) sa nemení; nový contract nevznikol (`DESIGN-CONTRACT-R-RealTimeAktualizaciaUloh.md`).

## Overenie vstupov
- Requirement `approved`, DEC-1..DEC-5 rozhodnuté; QR-005, US-005, US-006, SC-033..035 existujú.
- ADR-002/003/004 Accepted; technológia podľa ADR-004 (Python ≥ 3.12, stdlib, unittest, in-memory); nový ADR nevzniká (DEC-2); deployable Artifact not applicable.
- `AC-UdrzbaAServis`: `allowed_dependencies: []`; AS-ServisneTickety (INT-001) aj AS-SpravaUlohAPoziadaviekUdrzby (INT-002) vystavuje AI-RecepcneRozhranie. Hranice sa nemenia.
- Východisko: `python -m unittest discover -s tests` = 65 testov OK; žiadny test ani kód nespomína SC-033..035.
- `approval.yaml` k `servisne-tickety` má `specification_version: 0.1.0`; contract sa nezmenil, iba poznámka (DESIGN report).

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-RealTimeAktualizaciaUloh"
  specification_baseline: "0.3.0"
  reason: "Doplniť acceptance testy pre SC-033..035; kód sa zmení iba ak testy odhalia rozdiel voči approved contractu"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]
    business_processes: ["BP-VykonanieUdrzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-ServisneTickety", "AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-001", "INT-002", "servisne-tickety 0.1.1 (bez zmeny)"]
    data_objects: ["DO-UdrzbovaPoziadavka"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: ["SC-033", "SC-034", "SC-035"]
    tests: ["nový: tests/test_real_time_uloh_akceptacia.py"]
  open_questions: []
```

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `tests/test_real_time_uloh_akceptacia.py` | nový; jeden test na scenár SC-033, SC-034, SC-035 cez HTTP rozhranie nad in-memory úložiskom (existujúce pomocné metódy z `podpora.py`) |
| `src/**` | **bez zmeny**, ak testy prejdú (správanie už vyplýva z synchrónneho čítania aktuálneho stavu, ADR-002/003); pri rozdiele sa vráti do DESIGN_CONTRACT, nie do zmeny approved contractu |
| `tests/podpora.py`, existujúce testy | bez zmeny |
| approved contract, mapping, approval, spec, ADR | bez zmeny |

Nevytvára sa: nový komponent, dependency, operácia, event, push, UML, databázový návrh, ADR.

## Mapovanie
SC-033 → `zmenitStavServisnehoTicketu` + `zobrazitServisnyTicket` (recepčný, INT-001, BR-001, QR-005); SC-034 → `vytvoritServisnyTicket` + `zobrazitServisneTickety` (pracovník údržby, INT-002, BR-002, QR-005); SC-035 → `zmenitStavServisnehoTicketu` + `zobrazitServisnyTicket` (pracovník údržby, INT-002, BR-002, QR-005).
