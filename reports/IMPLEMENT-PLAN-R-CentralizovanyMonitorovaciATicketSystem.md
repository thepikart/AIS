# IMPLEMENT_CHANGE plán – R-CentralizovanyMonitorovaciATicketSystem

Mode: IMPLEMENT_CHANGE, specification baseline 0.12.0, architektonický baseline B-02.

## Overenie vstupov
- Approved contracts `it-tickety` a `monitorovanie` 0.1.0 (it-tickety.approval.yaml, `unresolved_decisions: []`), mapping s N1..N7.
- Requirement (DEC-1..9), BR-066..073, QR-026, QR-027, SC-232..246, LC-DO-ITTicket, DO-ITTicket: approved. ADR-012: Accepted.
- Technológia podľa DEC-8 a ADR-004 (Python, štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable.

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-CentralizovanyMonitorovaciATicketSystem"
  specification_baseline: "0.12.0"
  reason: "Candidate code a tests pre contracts it-tickety a monitorovanie 0.1.0"
  affected:
    goals: ["G-IntegrovanaNonstopPodpora"]
    actors_roles: ["ROLE-DevOpsCloudInzinier"]
    business_processes: []        # not applicable (DEC-4)
    business_services: []         # not applicable (DEC-4)
    application_services: []      # not applicable (DEC-4)
    application_components: []    # AC-HotelovaAplikacia a AC-IntegracnaBrana sú iba sledované ciele, bez zmeny
    interfaces_contracts: ["it-tickety 0.1.0", "monitorovanie 0.1.0"]
    data_objects: ["DO-ITTicket"]
    technology_elements: ["TS-MonitoringSystemu", "SSW-MonitorovaciSystem"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-012"]
    scenarios: ["SC-232..SC-246"]
    tests: ["nové: test_it_tickety_akceptacia, test_it_tickety_contract, test_it_tickety_domena_uloziste"]
  open_questions: []
```

## Architektonická kontrola
- Application Structure: code zastupuje SSW-MonitorovaciSystem (DEC-3), nie je Application Component. Preto je v samostatnom balíku, ktorý žiadny komponent nepoužíva a sám žiadny neimportuje.
- Cooperation: interakcia medzi komponentmi nevzniká. Technology Usage: služba obsluhuje Hotelovú aplikáciu a Integračnú bránu.
- Usage a Service Realization: not applicable (DEC-4).
- Protokol kontroly sa neurčuje (ADR-012): dostupnosť zisťuje vstreknutá funkcia `zistit_dostupnost`, v testoch náhrada. HTTP klient ani plánovač nevzniká.
- HTTP server rozhrania je v balíku monitoringu, aby nezávisel od sledovanej Hotelovej aplikácie.

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/monitorovaci_system/__init__.py` | nový balík |
| `src/monitorovaci_system/domena.py` | IT ticket, záznam, ciele, stavy, chyby |
| `src/monitorovaci_system/uloziste.py` | port a in-memory úložisko; atomické vyriešenie (BR-073) a založenie automatických ticketov (BR-068) |
| `src/monitorovaci_system/sluzby.py` | práca s ticketmi a kontrola dostupnosti |
| `src/monitorovaci_system/rozhranie.py` | tri HTTP operácie a server |
| `tests/podpora_monitoring.py` | náhrada cieľov, nespoľahlivé úložisko, HTTP klient |
| `tests/test_it_tickety_*.py` | scenáre SC-232..246, contract, hraničné prípady |
| `tests/test_hranice.py` | hranice nového balíka |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |
| `reports/IMPLEMENT-RESULT-R-CentralizovanyMonitorovaciATicketSystem.md` | výsledok a quality gates |

Nemením: approved contracts, `components.yaml`, code ostatných komponentov.

## ADR
Nový ADR nie je potrebný.
