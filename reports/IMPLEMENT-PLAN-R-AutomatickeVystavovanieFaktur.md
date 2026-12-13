# IMPLEMENT_CHANGE plán – R-AutomatickeVystavovanieFaktur

Mode: IMPLEMENT_CHANGE, specification baseline 0.8.0, architektonický baseline B-02.

## Overenie vstupov
- Approved contract `fakturacia` 0.1.0 (fakturacia.approval.yaml, `unresolved_decisions: []`): HTTP contract aj vnútorné rozhranie.
- Requirement (DEC-1..18), BR-034..044, QR-015..017, SC-128..155, LC-DO-UctovnyDoklad: approved. ADR-007: Accepted.
- Technológia podľa ADR-004 (Python, štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable.

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-AutomatickeVystavovanieFaktur"
  specification_baseline: "0.8.0"
  reason: "Candidate code a tests pre INT-010..013 (contract fakturacia 0.1.0)"
  affected:
    goals: ["G-AutomatizaciaVyplnaniaUdajov"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-AutomatickaFakturacia", "AS-SpravaRezervaciiACheckIn", "AS-SpravaCennikovAOptimalizaciaCien", "AS-SpravaSpotreby"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-EvidenciaSpotreby", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba (bez zmeny kódu)", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["fakturacia 0.1.0", "fakturacia-zdroje 0.1.0", "sprava-cennikov 0.1.0", "INT-010", "INT-011", "INT-012", "INT-013"]
    data_objects: ["DO-UctovnyDoklad", "DO-KonzumnyListok", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-007"]
    scenarios: ["SC-128..SC-155"]
    tests: ["nové: test_fakturacia_akceptacia, test_fakturacia_contract, test_fakturacia_domena_uloziste"]
  open_questions: []
```

## Architektonická kontrola
- Application Structure / Cooperation: AC-FakturaciaAUctovnictvo smie iba čítať z AC-ManazmentACenotvorba, AC-RecepciaARezervacie a AC-EvidenciaSpotreby (ADR-007). Ako pri INT-006 (ADR-006) sú porty v balíku konzumenta a adaptéry v AC-HotelovaAplikacia; balík fakturácie neimportuje iné komponenty.
- Usage / Service Realization: AS-AutomatickaFakturacia poskytuje AC-FakturaciaAUctovnictvo; vystavuje ju AI-RecepcneRozhranie (DEC-10, iba textovo).

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/evidencia_spotreby/{__init__,uloziste,sluzby}.py` | nový balík AC-EvidenciaSpotreby: konzumné lístky iba na čítanie (INT-013) |
| `src/fakturacia_a_uctovnictvo/{__init__,domena,porty,uloziste,sluzby}.py` | nový balík AC-FakturaciaAUctovnictvo: ocenenie, platnosť údajov, atomické číslovanie, služba |
| `src/recepcia_a_rezervacie/domena.py` | nepovinný parameter `typ_izby` na konci konštruktora (DO-ZaznamRezervacie.typIzby) |
| `src/recepcia_a_rezervacie/pre_fakturaciu.py` | čítanie rezervácie a mena hosťa (INT-012) |
| `src/hotelova_aplikacia/vnutorne_volania.py` | adaptéry INT-011, INT-012, INT-013 |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | cesty `/faktury…`; ostatné bez zmeny |
| `tests/podpora.py`, `tests/test_hranice.py` | prostredie pre fakturáciu, hranice nových balíkov |
| `tests/test_fakturacia_akceptacia.py` | test na každý scenár SC-128..155 |
| `tests/test_fakturacia_contract.py` | cesty, operationId, kódy, polia a vnútorné rozhranie voči approved contractom |
| `tests/test_fakturacia_domena_uloziste.py` | hraničné hodnoty, poradie kontrol, číslovanie, súbeh |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |
| `reports/IMPLEMENT-RESULT-R-AutomatickeVystavovanieFaktur.md` | výsledok, quality gates, traceability |

Nemením: approved contracty, `components.yaml`, kód AC-ManazmentACenotvorba.

## Implementačné voľby (v rámci contractu)
- Sumy sa počítajú v desiatkových číslach.
- `typIzby` je v kóde nepovinný, aby chýbajúca hodnota viedla k 409 (SC-136) a existujúce dáta ostali platné.
- Číslo a čas vystavenia sa prideľujú spolu pod jedným zámkom až po úspešnej kontrole údajov (BR-040).
- Množstvo `2.0` je celé číslo; `2.5` je neplatné (BR-041).

## Quality gates
`python -m unittest discover -s tests` (naposledy 213 OK) vrátane nových testov.

## ADR
Nový ADR nie je potrebný.
