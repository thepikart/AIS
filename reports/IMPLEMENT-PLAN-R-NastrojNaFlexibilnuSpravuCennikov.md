# IMPLEMENT_CHANGE plán – R-NastrojNaFlexibilnuSpravuCennikov

Mode: IMPLEMENT_CHANGE, specification baseline 0.7.0, architektonický baseline B-02.
Stav: **rozhodnuté a vykonané.** Zadanie bolo opravené na `sprava-cennikov` 0.1.0; výsledok je v IMPLEMENT-RESULT. Text nižšie opisuje stav pri plánovaní.

## Overenie vstupov
- Zadanie uvádza approved contract `vyhladavanie-rezervacii` 0.1.0. Ten patrí k R-KomplexneVyhladavacieMoznosti (jediná operácia `vyhladatRezervacie`) a neobsahuje žiadnu operáciu pre cenníky. Rozpor, pozri DECISION REQUIRED.
- Pre tento Requirement existuje approved `sprava-cennikov` 0.1.0 (sprava-cennikov.approval.yaml, `unresolved_decisions: []`). Plán nižšie **predpokladá tento contract** a platí iba po jeho potvrdení.
- Requirement, procesy, AC-ManazmentACenotvorba, DO-CennikATarify, INT-008, INT-009, BR-025..033, QR-012..014 majú stav approved (DEC-1..21, SC-100..127).
- Technológia podľa ADR-004 a DEC-4 (Python, štandardná knižnica, unittest, in-memory úložisko); deployable Artifact not applicable (DEC-21).

## Impact analysis
```yaml
change:
  mode: "IMPLEMENT_CHANGE"
  requirement: "R-NastrojNaFlexibilnuSpravuCennikov"
  specification_baseline: "0.7.0"
  reason: "Candidate code a tests pre INT-008 a INT-009 (contract sprava-cennikov 0.1.0, na potvrdenie)"
  affected:
    goals: ["G-OptimalizaciaCienAVynosov"]
    actors_roles: ["ROLE-HotelovyManazer", "ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-NastavenieCennika", "BP-VyhodnotenieObsadenostiAVynosov"]
    business_services: ["BS-SpravaCien"]
    application_services: ["AS-SpravaCennikovAOptimalizaciaCien"]
    application_components: ["AC-ManazmentACenotvorba", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-008", "INT-009", "sprava-cennikov 0.1.0"]
    data_objects: ["DO-CennikATarify"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004"]
    scenarios: ["SC-100..SC-127"]
    tests: ["nové: test_cennik_akceptacia, test_cennik_contract, test_cennik_domena_uloziste"]
  open_questions: ["ktorý approved contract platí"]
```

## Architektonická kontrola
- Application Structure / Cooperation: AC-ManazmentACenotvorba nemá `allowed_dependencies`; nový balík neimportuje iné komponenty a iné komponenty neimportujú jeho.
- Usage / Service Realization: AS-SpravaCennikovAOptimalizaciaCien poskytuje AC-ManazmentACenotvorba; vystavuje ju AI-RecepcneRozhranie (DEC-13, iba textovo).

## Generation plan po súboroch
| Súbor | Zmena |
|---|---|
| `src/manazment_a_cenotvorba/__init__.py` | nový balík komponentu |
| `src/manazment_a_cenotvorba/domena.py` | cenník, tarifa, stavy, platnosť údajov (BR-025, 026), prekrytie (BR-029) |
| `src/manazment_a_cenotvorba/uloziste.py` | port a in-memory úložisko; atomická kontrola stavu a prekrytia pod zámkom (BR-027, 029, 031) |
| `src/manazment_a_cenotvorba/sluzby.py` | služba: roly, 7 operácií, posledná zmena (BR-028, 030, 032) |
| `src/hotelova_aplikacia/recepcne_rozhranie.py` | cesty `/cenniky…` podľa contractu; ostatné cesty bez zmeny |
| `tests/podpora.py` | služba a nespoľahlivé úložisko cenníkov, pomocníci |
| `tests/test_hranice.py` | nový balík medzi lokálne a kontrola jeho nezávislosti |
| `tests/test_cennik_akceptacia.py` | test na každý scenár SC-100..127 |
| `tests/test_cennik_contract.py` | cesty, operationId, kódy a polia voči approved contractu |
| `tests/test_cennik_domena_uloziste.py` | hraničné hodnoty, prekrytie, súbežná aktivácia |
| `spec/traceability/traceability.yaml` | väzby operácií na scenáre a testy |
| `reports/IMPLEMENT-RESULT-R-NastrojNaFlexibilnuSpravuCennikov.md` | výsledok, quality gates, traceability |

Nemením: approved contracty, `components.yaml`, existujúce komponenty.

## Implementačné voľby (v rámci contractu, na kontrolu)
- Ceny sa čítajú ako desiatkové čísla (N4); `NaN` a `Infinity` sú 400.
- Dátum iba v tvare `RRRR-MM-DD`.
- Typ izby sa porovnáva cez `casefold` po orezaní medzier; iná Unicode normalizácia sa nerobí.
- `idCennika` je neprehľadný reťazec generovaný systémom (ako idTicketu v ADR-004).
- Poradie kontrol 401, 403, 400, 404, 409 (BR-033); nedostupné úložisko je 503; nepodporovaná metóda 405 ako pri existujúcich cestách.

## Quality gates
`python -m unittest discover -s tests` (naposledy 175 OK) vrátane nových contract, acceptance a hraničných testov.

## ADR
Nový ADR nie je potrebný.
