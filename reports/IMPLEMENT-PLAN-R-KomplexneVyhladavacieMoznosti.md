# IMPLEMENT_CHANGE plán – R-KomplexneVyhladavacieMoznosti

Mode: IMPLEMENT_CHANGE, specification baseline 0.6.0, architektonický baseline B-01.
Approved contract: `spec/contracts/approved/vyhladavanie-rezervacii.openapi.yaml` 0.1.0 (`vyhladavanie-rezervacii.approval.yaml`: approved, Adriana, 2026-11-23, `unresolved_decisions: []`). Contract ani mapping nemením.

## Overenie vstupov
- Contract, mapping a approval existujú; Requirement, INT-007, BP-PrijatieRezervacie a DO-ProfilHosta majú stav approved; DEC-1..16, BR-019..023, QR-009..011 a SC-079..098 sú v spec.
- Technológia podľa ADR-004 (Python, iba štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable (DEC-8, deployment.yaml).
- Application Usage (AU): AS-VyhladavanieRezervacii je pripojená na Recepčné rozhranie, preto ju vystavuje `AI-RecepcneRozhranie`. Application Structure (AST): AC-RecepciaARezervacie pristupuje k DO-ProfilHosta; vlastníctvo je textové rozhodnutie DEC-11.
- Boundaries: vyhľadávanie nepoužíva stav izby ani AC-UdrzbaAServis (BR-020), preto nové volania medzi komponentmi nevznikajú.
- Východisko: `python -m unittest discover -s tests` = 137 testov OK pred zmenou.

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-KomplexneVyhladavacieMoznosti"
  specification_baseline: "0.6.0"
  reason: "Candidate code a tests podľa approved contractu vyhladavanie-rezervacii 0.1.0 (INT-007)"
  affected:
    goals: ["G-ZrychleneVyhladavacieProcesy"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-PrijatieRezervacie"]
    business_services: ["BS-SpravaRezervacii"]
    application_services: ["AS-VyhladavanieRezervacii"]
    application_components: ["AC-RecepciaARezervacie", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-007", "vyhladavanie-rezervacii 0.1.0"]
    data_objects: ["DO-ZaznamRezervacie (iba čítanie)", "DO-ProfilHosta (iba čítanie)"]
    technology_elements: []   # not applicable (DEC-8)
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: ["SC-079..SC-098"]
    tests: ["nové: test_vyhladavanie_akceptacia, test_vyhladavanie_contract, test_vyhladavanie_domena_uloziste"]
  open_questions: []
```

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/recepcia_a_rezervacie/uloziste.py` | port `UlozisteProfilovHosta` (iba čítanie mena) a in-memory implementácia; DO-ProfilHosta vlastní komponent (DEC-11) |
| `src/recepcia_a_rezervacie/vyhladavanie.py` | nová `VyhladavanieRezervaciiSluzba` (AS-VyhladavanieRezervacii): kontrola roly, vstupu, zhoda kritérií, zoradenie |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | cesta `GET /rezervacie`, mapovanie výsledku a chýb; ostatné cesty bez zmeny |
| `tests/podpora.py` | prostredie dostane službu vyhľadávania a úložisko profilov; pomocníci |
| `tests/test_vyhladavanie_akceptacia.py` | jeden test na každý scenár SC-079..098 |
| `tests/test_vyhladavanie_contract.py` | kódy, cesta, operationId a polia voči approved contractu |
| `tests/test_vyhladavanie_domena_uloziste.py` | zhoda mena, prekrytie obdobia, zoradenie, hranice komponentu, bez zápisu |
| `reports/IMPLEMENT-RESULT-R-KomplexneVyhladavacieMoznosti.md` | výsledok a traceability |

Nemením: approved contracty, `components.yaml`, `traceability.yaml`, kalendár a stav izby.

## Rozhodnutia implementácie (v rámci contractu a ADR-004)
- Rezervácia odkazuje na profil cez existujúce pole `host` (referencia); meno sa číta z úložiska profilov. Referencia sa nikdy nevracia.
- Opakovaný query parameter, prázdna hodnota a neznámy `stav` sú 400; neznáme parametre sa ignorujú. Spec ich neurčuje, preto ide o návrh na kontrolu (pozri výsledok).
- Poradie kontrol: 401, 403, 400, vyhľadanie (503).
