# IMPLEMENT_CHANGE plán – R-AutomatickaAktualizaciaStavuIzby

Mode: IMPLEMENT_CHANGE, specification baseline 0.2.0, architektonický baseline B-01.
Approved contract: `spec/contracts/approved/stav-izby.openapi.yaml` 0.1.0 (`stav-izby.approval.yaml`: approved, Flóra, 2026-11-22, `unresolved_decisions: []`). Contract ani mapping nemením.

## Overenie vstupov
- Approved contract a approval existujú, verzia 0.1.0 sa zhoduje; spec 0.2.0.
- ADR-005 a ADR-003 Accepted; technológia podľa ADR-004 (Python ≥ 3.12, iba štandardná knižnica, unittest, in-memory úložisko; deployable Artifact not applicable, F13).
- Application Structure: AC-UdrzbaAServis poskytuje AS-RealTimeStavIzieb, vlastní DO-StavIzby, `allowed_dependencies: []`. AI-RecepcneRozhranie (AC-HotelovaAplikacia) používa iba aplikačné API AC-UdrzbaAServis (rovnako ako pre INT-001/002). Hranice sa nemenia.
- Application Usage nezobrazuje AS-RealTimeStavIzieb ↔ rozhranie; základom je ADR-005 (DEC-4), prijaté v approval.yaml (O1).
- Východisko: `python -m unittest discover -s tests` = 34 testov OK.

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-AutomatickaAktualizaciaStavuIzby"
  specification_baseline: "0.2.0"
  reason: "Candidate code a tests podľa approved contractu stav-izby 0.1.0 (INT-003, INT-004)"
  affected:
    goals: ["G-RealTimePrehladStavuIzieb"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]
    business_processes: ["BP-AktualizaciaStavuIzby"]
    business_services: []
    application_services: ["AS-RealTimeStavIzieb"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-003", "INT-004", "stav-izby 0.1.0"]
    data_objects: ["DO-StavIzby"]
    technology_elements: []   # not applicable (F13)
    work_packages_deliverables: []
    decisions: ["ADR-003", "ADR-004", "ADR-005"]
    scenarios: ["SC-018..SC-032"]
    tests: ["nové: test_stav_izby_akceptacia, test_stav_izby_contract, test_stav_izby_domena_uloziste"]
  open_questions: []
```

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/udrzba_a_servis/domena.py` | pridať DO-StavIzby (`StavIzby`, hodnoty, `zaznamenaj`): BR-008 (iba zmena na iný stav, rovnaký stav `NeplatnyPrechod`), BR-009 (default `Pripravena`), BR-010 (rola a čas poslednej zmeny); existujúci kód bez zmeny |
| `src/udrzba_a_servis/uloziste.py` | pridať port `UlozisteStavovIzieb` a `PametoveUlozisteStavovIzieb` s atomickou zmenou pod zámkom (BR-011, bez zámku na úrovni business, posledný platný zápis) |
| `src/udrzba_a_servis/sluzby.py` | pridať `RealTimeStavIzbiebSluzba` (AS-RealTimeStavIzieb): `zobrazit`, `zoznam`, `zaznamenat`; BR-006 oprávnenia, validácia vstupu (400), poradie 403 → 400 → 409; nezávisí od ticketov (BR-007) |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | doplniť smerovanie `/stavy-izieb`, `/stavy-izieb/{cisloIzby}`, `/stavy-izieb/{cisloIzby}/zmeny-stavu`, JSON tvar `StavIzby`; chyby a 401 rovnako ako doteraz (profil); konštruktor dostane tretiu službu |
| `tests/podpora.py` | spoločné prostredie: úložisko izieb s simuláciou nedostupnosti, pomocníci; konštruktor rozhrania |
| `tests/test_stav_izby_akceptacia.py` | jeden test na scenár SC-018..SC-032 (vrátane SC-024 cez servisný ticket) |
| `tests/test_stav_izby_contract.py` | cesty, operationId a každý dokumentovaný kód z approved contractu vyvolaný, správny typ obsahu, tvar `StavIzby`, poradie kontrol |
| `tests/test_stav_izby_domena_uloziste.py` | BR-008/009/010 unit; BR-011 súbeh (iba jeden z paralelných zápisov uspeje) |

Nemenené: approved contract, mapping, approval, requirements, rules, ADR, `test_hranice.py` (kontroluje aj nový kód), `test_contract.py` (servisne-tickety).
Nevytvára sa: nový komponent, dependency, UML, databázový návrh, event, deployable Artifact, ADR (žiadna nová významná voľba).

## Pravidlá a mapovanie
BR-006 → služba (oprávnenia); BR-007 → izolácia od ticketov (SC-024); BR-008 → doména + 400/409; BR-009 → default a zoznam iba zaznamenaných; BR-010 → polia `zmenil`, `zmeneneKedy`; BR-011 → atomický zápis v úložisku; QR-003 → 503 pri nedostupnosti, bez retry; QR-004 → 401/403 (X-Role).
