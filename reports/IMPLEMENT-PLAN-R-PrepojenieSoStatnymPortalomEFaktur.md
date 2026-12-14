# IMPLEMENT_CHANGE plán – R-PrepojenieSoStatnymPortalomEFaktur

Mode: IMPLEMENT_CHANGE, specification baseline 0.11.0, architektonický baseline B-02.

## Overenie vstupov
- Approved contract `e-faktury` 0.1.0 (e-faktury.approval.yaml, `unresolved_decisions: []`): HTTP contract, port statny-portal, mapping s N1..N8.
- Requirement (DEC-1..13), BR-060..065, QR-024, QR-025, SC-219..231, LC-OdoslanieEFaktury: approved. ADR-011: Accepted.
- Technológia podľa ADR-004 (Python, štandardná knižnica, unittest, in-memory úložisko, DEC-13); deployable Artifact not applicable (DEC-12).

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-PrepojenieSoStatnymPortalomEFaktur"
  specification_baseline: "0.11.0"
  reason: "Candidate code a tests pre INT-019 až INT-021 (contract e-faktury 0.1.0)"
  affected:
    goals: ["G-EvidenciaFakturSFS"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-SynchronizaciaSExternymiSystemami"]
    application_services: ["AS-AutomatickaFakturacia"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-IntegracnaBrana"]
    interfaces_contracts: ["e-faktury 0.1.0", "statny-portal 0.1.0", "AI-RozhranieTerminalu", "INT-019", "INT-020", "INT-021"]
    data_objects: ["DO-UctovnyDoklad", "DO-DanovyVykaz"]
    technology_elements: ["NODE-ServerPortaluEFaktur (iba port, náhrada v testoch)"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-011"]
    scenarios: ["SC-219..SC-231"]
    tests: ["nové: test_efaktury_akceptacia, test_efaktury_contract, test_efaktury_domena_uloziste"]
  open_questions: []
```

## Architektonická kontrola
- Application Structure: DO-UctovnyDoklad patrí AC-FakturaciaAUctovnictvo; evidencia odoslania je pri ňom. DO-DanovyVykaz sa neukladá.
- Cooperation a dependencies: port je vo fakturácii, implementuje ho AC-IntegracnaBrana (ADR-011). Fakturácia od brány nezávisí.
- Usage / Service Realization: AS-AutomatickaFakturacia poskytuje AC-FakturaciaAUctovnictvo (DEC-5); operácie vystavuje AI-RozhranieTerminalu (DEC-4).
- Protokol skutočného portálu sa neurčuje (ADR-011), preto nevzniká HTTP klient portálu. Brána odovzdáva e-faktúru objektu s metódou `odoslat`, v testoch náhrade (ako pri banke).

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/fakturacia_a_uctovnictvo/porty.py` | port na štátny portál (INT-020), EFaktura, OdpovedPortalu, PortalNedostupny |
| `src/fakturacia_a_uctovnictvo/e_faktury.py` | nový: stav odoslania a služba odoslania a čítania stavu |
| `src/fakturacia_a_uctovnictvo/uloziste.py` | evidencia odoslania pri faktúre, atomický začiatok odoslania (BR-063, BR-065) |
| `src/fakturacia_a_uctovnictvo/rozhranie_terminalu.py` | dve operácie contractu |
| `src/integracna_brana/e_faktury.py` | nový: implementácia portu (INT-021) |
| `tests/podpora.py` | náhrada portálu, pomocníci |
| `tests/test_efaktury_*.py` | scenáre SC-219..231, contract, hraničné prípady |
| `tests/test_hranice.py` | povoliť bráne `e_faktury.py` závislosť iba od portu fakturácie |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |
| `reports/IMPLEMENT-RESULT-R-PrepojenieSoStatnymPortalomEFaktur.md` | výsledok a quality gates |

Nemením: approved contracts, `components.yaml`, contract a operácie fakturácie a párovania, ostatné komponenty.

## ADR
Nový ADR nie je potrebný.
