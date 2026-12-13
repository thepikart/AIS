# DESIGN_CONTRACT report – R-AutomatickeVystavovanieFaktur

Stav: report návrhu. **Aktualizácia 2026-12-13:** contract 0.1.0 vrátane N1..N7 schválil človek a je v `spec/contracts/approved/` (fakturacia.approval.yaml). Text nižšie opisuje stav pri návrhu.

## Pochopenie úlohy
Navrhnúť contract pre INT-010 až INT-013 podľa approved architecture a contract-design-profile.yaml a namapovať každú operáciu.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.8.0, B-02 (views s prefixom B-01 sú v manifeste registrované ako approved).

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..18), actors-processes, service-realization, components, data-objects, interactions (INT-010..013), lifecycles, business-rules (BR-034..044), quality-requirements (QR-015..017), glossary, US-016, US-017 a features, contract-design-profile.yaml, ADR-004, ADR-006 (vzor), ADR-007 (Accepted), approved contract sprava-cennikov 0.1.0.

Obrázky (manifest: approved, Adriana):

| Obrázok | Použitá väzba |
|---|---|
| B-02-service-realization | Automatická fakturácia obsluhuje Vyúčtovanie a fakturáciu |
| B-02-business-process-cooperation-01, -04 | proces číta Rezerváciu a Spotrebu, zapisuje Faktúru |
| B-01-requirements-realization | Automatická fakturácia realizuje Requirement |
| B-02-application-usage | proces číta a zapisuje Faktúru; Automatická fakturácia nie je zobrazená |
| B-01-application-structure | vlastnené Data Objects (view zobrazuje iba Access) |
| B-01-information-structure | Účtovný doklad realizuje Faktúru, Konzumný lístok Spotrebu |

## Chýbajúce informácie alebo rozpory
Blokujúca integračná ani business otázka nevznikla.
- Väzby z obrázkov, ktoré sa **nedajú overiť** a neodhadujú sa: rozhranie služby (contract sa opiera o DEC-10), závislosti fakturácie na troch komponentoch a priradenie AS-SpravaSpotreby ku komponentu (ADR-007).
- Vlastníctvo Data Objects je textové rozhodnutie; view zobrazuje iba Access.
- Správanie po 9999. faktúre v roku spec neurčuje (N6).
- Úložisko je in-memory (ADR-004): po reštarte sa faktúry stratia a číselný rad začne znova od 0001. Pre candidate code je to prijaté obmedzenie, pre prevádzku by nevyhovovalo.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-AutomatickeVystavovanieFaktur"
  specification_baseline: "0.8.0"
  reason: "Navrhnúť contract INT-010 až INT-013"
  affected:
    goals: ["G-AutomatizaciaVyplnaniaUdajov"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-AutomatickaFakturacia", "AS-SpravaCennikovAOptimalizaciaCien", "AS-SpravaRezervaciiACheckIn", "AS-SpravaSpotreby"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba", "AC-EvidenciaSpotreby", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["fakturacia 0.1.0 (proposed)", "fakturacia-zdroje 0.1.0 (proposed)", "sprava-cennikov 0.1.0 (použitie bez zmeny)", "AI-RecepcneRozhranie", "INT-010", "INT-011", "INT-012", "INT-013"]
    data_objects: ["DO-UctovnyDoklad", "DO-ZaznamRezervacie", "DO-ProfilHosta", "DO-CennikATarify", "DO-KonzumnyListok"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-007"]
    scenarios: ["SC-128..SC-155"]
    tests: []
  open_questions: ["N1..N7 (potvrdenie volieb návrhu)"]
```

## Navrhovaný výstup
- [fakturacia.openapi.yaml](../spec/contracts/approved/fakturacia.openapi.yaml): vystavenie, zoznam, detail.
- [fakturacia-zdroje.interface.yaml](../spec/contracts/approved/fakturacia-zdroje.interface.yaml): vnútorné čítanie rezervácie a spotreby.
- [fakturacia.mapping.yaml](../spec/contracts/approved/fakturacia.mapping.yaml)

Event sa nenavrhuje (DEC-10). Nové ADR nevzniká.

## Validation results
- PASS: tri YAML súbory sa dajú načítať; všetky lokálne $ref sa rozložia; operationId sú jedinečné.
- PASS: SC-128..155, BR-034..044 a QR-015..017 sú priradené; scenáre a rules v contracte a mappingu sa zhodujú. SC-142 nemá operáciu (overuje, že check-out faktúru nevystaví).
- PASS: použité ID existujú v textových podkladoch.
- UNKNOWN: úplná validácia voči OpenAPI 3.1 schéme (validátor nie je nainštalovaný).
- Schéma nevynúti a musí to implementácia: stav rezervácie, jedna faktúra na rezerváciu aj pri súbehu, ocenenie nocí, súčty, číselný rad bez medzier.

### Approval checklist (AGENTS kap. 9)
| Podmienka | Výsledok |
|---|---|
| Každá operácia má business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | PASS |
| Názvy podľa glossary | PASS |
| Pozitívne a negatívne scenáre s pozorovateľným výsledkom | PASS; 401 pre vystavenie nemá vlastný scenár (pokrýva QR-015) |
| Rules, invariants a lifecycle overiteľné | PASS |
| Authentication, authorization, audit, citlivé údaje | PASS; vnútorné rozhrania na potvrdenie (N3) |
| Error behavior a retry/idempotency | PASS; N1, N2, N6, N7 na potvrdenie |
| Project policy | PASS |
| Breaking changes | not applicable (nové contracty; sprava-cennikov sa nemení) |
| Relevantné DECISION REQUIRED uzavreté | PASS |

## Traceability summary
G-AutomatizaciaVyplnaniaUdajov → R-AutomatickeVystavovanieFaktur → US-016, US-017 → BR-034..044, QR-015..017 → SC-128..155 → operácie contractov (INT-010..013, AS-AutomatickaFakturacia, AC-FakturaciaAUctovnictvo, DO-UctovnyDoklad). Testy a code neexistujú. traceability.yaml operácie contractu zatiaľ neobsahuje (v tomto režime sa nemení).

## Decision required / ADR
Žiadne DECISION REQUIRED. Na ľudské potvrdenie: N1..N7 (v mappingu) a schválenie verzie 0.1.0. ADR nevzniká.
