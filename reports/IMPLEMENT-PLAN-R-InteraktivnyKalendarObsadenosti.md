# IMPLEMENT_CHANGE plán – R-InteraktivnyKalendarObsadenosti

Mode: IMPLEMENT_CHANGE, specification baseline 0.5.0, architektonický baseline B-01.
Approved contract: `spec/contracts/approved/kalendar-obsadenosti.openapi.yaml` 0.1.0 (`kalendar-obsadenosti.approval.yaml`: approved, Adriana, 2026-11-23, `unresolved_decisions: []`). Contract ani mapping nemením.
Rozdiel voči zadaniu: prompt uvádza „servisne-tickety 0.1.1 (nový contract nevznikol)“. V repozitári však nový approved contract `kalendar-obsadenosti` existuje (commit 8f8a2a6) a pre tento Requirement je jediný relevantný. `servisne-tickety` a `stav-izby` sa nemenia. Implementujem podľa `kalendar-obsadenosti`.

## Overenie vstupov
- Contract a approval existujú, verzia 0.1.0; spec 0.5.0; DEC-1..19, ADR-006 (Accepted), BR-012..018, QR-006..008, LC-DO-ZaznamRezervacie a SC-036..078 sú v spec.
- Technológia podľa ADR-004 (Python ≥ 3.12, iba štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable (DEC-8).
- Application Structure/Cooperation (B-01, otvorené v PREPARE_SPEC): AC-RecepciaARezervacie vlastní DO-ZaznamRezervacie, poskytuje AS-SpravaRezervaciiACheckIn; `allowed_dependencies: [AC-UdrzbaAServis]` iba čítanie stavu izby cez AS-RealTimeStavIzieb (INT-006, ADR-006). Väzba nie je v ACO/AST, vychádza z DEC-5, DEC-12 a ADR-006.
- Application Usage: AS-SpravaRezervaciiACheckIn je pripojená na Recepčné rozhranie (AU), preto ho vystavuje `AI-RecepcneRozhranie`.
- Východisko: `python -m unittest discover -s tests` = 68 testov OK (overené pred zmenou).

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-InteraktivnyKalendarObsadenosti"
  specification_baseline: "0.5.0"
  reason: "Candidate code a tests podľa approved contractu kalendar-obsadenosti 0.1.0 (INT-005, INT-006)"
  affected:
    goals: ["G-PrehladBlokovanychAObsadenychIzieb"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-CheckIn", "BP-CheckOut"]
    business_services: []
    application_services: ["AS-SpravaRezervaciiACheckIn", "AS-RealTimeStavIzieb (iba čítanie)"]
    application_components: ["AC-RecepciaARezervacie", "AC-UdrzbaAServis (bez zmeny)", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-005", "INT-006", "kalendar-obsadenosti 0.1.0", "stav-izby 0.1.0 (bez zmeny)"]
    data_objects: ["DO-ZaznamRezervacie", "DO-StavIzby (iba čítanie)"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-003", "ADR-004", "ADR-005", "ADR-006"]
    scenarios: ["SC-036..SC-078"]
    tests: ["nové: test_kalendar_akceptacia, test_kalendar_contract, test_kalendar_domena_uloziste, test_hranice_kalendar"]
  open_questions: []
```

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/recepcia_a_rezervacie/__init__.py` | nový balík komponentu AC-RecepciaARezervacie |
| `src/recepcia_a_rezervacie/domena.py` | `Rezervacia` (DO-ZaznamRezervacie) s LC-DO-ZaznamRezervacie (`check_in`, `check_out`; BR-014, BR-016), `zasahuje(den)`, výnimky `NeplatnyPrechodRezervacie`, `IzbaVUdrzbe` (dovod, BR-015) |
| `src/recepcia_a_rezervacie/porty.py` | port `CitanieStavuIzieb` (INT-006, iba čítanie) a `StavIzbNedostupny`; komponent nezávisí od AC-UdrzbaAServis priamo |
| `src/recepcia_a_rezervacie/uloziste.py` | port `UlozisteRezervacii` + in-memory implementácia s atomickou zmenou pod zámkom (BR-018), `UlozisteRezervaciiNedostupne` |
| `src/recepcia_a_rezervacie/sluzby.py` | `KalendarObsadenostiSluzba` (AS-SpravaRezervaciiACheckIn): kalendár (BR-012, BR-013, BR-017), detail, check-in, check-out; poradie kontrol 403 → 400 → 404 → 409 → stav izby (503 / 409 IzbaVUdrzbe) podľa DEC-19 |
| `src/hotelova_aplikacia/vnutorne_volania.py` | adaptér INT-006: `RealTimeStavIzbiebSluzba` pod rolou ACT-Recepcny → port `CitanieStavuIzieb` (iba čítanie, ADR-006) |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | smerovanie `/obsadenosti-izieb`, `/obsadenosti-izieb/{cisloIzby}/dni/{datum}`, `/rezervacie/{id}/zapisy-check-inu` a `zapisy-check-outu`; JSON tvary; `dovod` v 409; 4. parameter konštruktora je voliteľný, existujúce správanie ostáva |
| `tests/podpora.py` | úložisko rezervácií s simuláciou nedostupnosti, zapojenie služby, pomocníci (iba pridanie) |
| `tests/test_kalendar_akceptacia.py` | jeden test na scenár SC-036..SC-078 |
| `tests/test_kalendar_contract.py` | cesty, operationId, každý dokumentovaný kód vyvolaný, typ obsahu, tvar odpovedí bez údajov hosťa, poradie kontrol |
| `tests/test_kalendar_domena_uloziste.py` | lifecycle, príznaky dňa, BR-018 súbeh |
| `tests/test_hranice_kalendar.py` | hranice: AC-RecepciaARezervacie nezávisí od AC-UdrzbaAServis ani AC-HotelovaAplikacia; AC-UdrzbaAServis nezávisí od AC-RecepciaARezervacie; iba štandardná knižnica |

Nemenené: approved contracty, mapping, approval, requirements, rules, ADR, `src/udrzba_a_servis/*`, existujúce testy okrem `podpora.py` (iba pridanie), `test_hranice.py`.
Nevytvára sa: nový komponent mimo AC-RecepciaARezervacie, dependency, UML, databázový návrh, event, vytváranie rezervácií cez API (DEC-9), Hlásenie pobytu (DEC-16), deployable Artifact, nový ADR (voľby sú pokryté ADR-004 a ADR-006).

## Pravidlá a mapovanie
BR-012/017 → služba kalendára; BR-013 → JSON tvary bez hosťa; BR-014/016/018 → doména a atomické úložisko; BR-015 → `IzbaVUdrzbe`, check-out bez čítania stavu izby; QR-006 → 503 bez retry, check-out nezávisí od stavu izieb; QR-007 → 401/403 (X-Role).
Testovacie rezervácie sa vkladajú priamo do úložiska (vznik rezervácie je mimo rozsahu, DEC-9).
