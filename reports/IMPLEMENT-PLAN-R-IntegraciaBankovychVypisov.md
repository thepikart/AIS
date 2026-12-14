# IMPLEMENT_CHANGE plán – R-IntegraciaBankovychVypisov

Mode: IMPLEMENT_CHANGE, specification baseline 0.9.0, architektonický baseline B-02.

## Overenie vstupov
- Approved contract `parovanie-platieb` 0.1.0 (parovanie-platieb.approval.yaml, `unresolved_decisions: []`): HTTP contract, port na bankový systém, mapping s N1..N9.
- Requirement (DEC-1..23), BR-045..053, QR-018..020, SC-158..179, LC-DO-BankovaTransakcia: approved. ADR-008: Accepted.
- Technológia podľa ADR-004 (Python, štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable.

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-IntegraciaBankovychVypisov"
  specification_baseline: "0.9.0"
  reason: "Candidate code a tests pre INT-014 a INT-015 (contract parovanie-platieb 0.1.0)"
  affected:
    goals: ["G-AutomatickeParovaniePlatieb"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-ParovaniePlatieb"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["parovanie-platieb 0.1.0", "bankovy-system 0.1.0", "INT-014", "INT-015"]
    data_objects: ["DO-BankovaTransakcia", "DO-UctovnyDoklad (iba čítanie)"]
    technology_elements: ["NODE-BankovySystem (iba port, náhrada v testoch)"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-008"]
    scenarios: ["SC-158..SC-179"]
    tests: ["nové: test_parovanie_akceptacia, test_parovanie_contract, test_parovanie_domena_uloziste"]
  open_questions: []
```

## Architektonická kontrola
- Application Structure: DO-BankovaTransakcia aj DO-UctovnyDoklad patria AC-FakturaciaAUctovnictvo, preto nevzniká nová závislosť medzi komponentmi.
- Cooperation: jediná nová externá závislosť je port na bankový systém v balíku fakturácie (ADR-008); reálny adaptér nevzniká.
- Usage / Service Realization: AS-ParovaniePlatieb poskytuje AC-FakturaciaAUctovnictvo; vystavuje ju AI-RecepcneRozhranie (DEC-6, iba textovo).

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/fakturacia_a_uctovnictvo/parovanie.py` | nový: DO-BankovaTransakcia, posúdenie platby, služba AS-ParovaniePlatieb |
| `src/fakturacia_a_uctovnictvo/porty.py` | port na bankový systém (INT-015) |
| `src/fakturacia_a_uctovnictvo/uloziste.py` | in-memory úložisko transakcií, atomické načítanie a párovanie |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | päť operácií contractu; ostatné cesty bez zmeny |
| `tests/podpora.py` | náhrada banky a pomocníci |
| `tests/test_parovanie_akceptacia.py` | test na každý scenár SC-158..179 |
| `tests/test_parovanie_contract.py` | cesty, operationId, kódy, polia a port voči approved contractu |
| `tests/test_parovanie_domena_uloziste.py` | hraničné hodnoty, N3..N9, poradie kontrol, súbeh, atomickosť |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |
| `reports/IMPLEMENT-RESULT-R-IntegraciaBankovychVypisov.md` | výsledok a quality gates |

Nemením: approved contracty, `components.yaml`, ostatné komponenty, `tests/test_hranice.py` (existujúca kontrola balíka fakturácie platí aj pre nový súbor).

## ADR
Nový ADR nie je potrebný.
