# DESIGN_CONTRACT report – R-NastrojNaFlexibilnuSpravuCennikov

Stav: report návrhu. **Aktualizácia 2026-12-13:** contract 0.1.0 vrátane N1..N7 schválil človek a je v `spec/contracts/approved/` (sprava-cennikov.approval.yaml). Text nižšie opisuje stav pri návrhu.

## Pochopenie úlohy
Navrhnúť contract pre INT-008 a INT-009 podľa approved architecture a contract-design-profile.yaml.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.7.0, B-02. Schválené zmeny (DEC-15..21, BR-025..033, QR-012..014, US-013..015, SC-100..127) sú súčasťou pracovnej vetvy.

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..21), actors-processes, service-realization, components, data-objects, interactions, lifecycles, business-rules, quality-requirements, glossary, US-013..015 a features, contract-design-profile.yaml, ADR-004, approved contract kalendar-obsadenosti 0.1.0 (vzor, nemenený).
Obrázky (manifest: approved, Adriana): B-02 BPC03 a Service Realization; B-01 Requirements Realization, Solution Concept, Application Structure, Application Usage, Application Cooperation, Information Structure, Technology Usage, Motivation.

## Chýbajúce informácie alebo rozpory
Blokujúca otázka nevznikla.
- AU view nezobrazuje väzbu služby na Recepčné rozhranie; contract sa v tomto bode opiera iba o schválený DEC-13.
- traceability.yaml zatiaľ neobsahuje operácie tohto contractu (v tomto režime sa nemení).
- X-Role mieša tvary ACT- a ROLE-; contract používa pre svoje roly hodnoty z profilu (ROLE-).

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-NastrojNaFlexibilnuSpravuCennikov"
  specification_baseline: "0.7.0"
  reason: "Navrhnúť contract INT-008 a INT-009"
  affected:
    goals: ["G-OptimalizaciaCienAVynosov"]
    actors_roles: ["ROLE-HotelovyManazer", "ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-NastavenieCennika", "BP-VyhodnotenieObsadenostiAVynosov"]
    business_services: ["BS-SpravaCien"]
    application_services: ["AS-SpravaCennikovAOptimalizaciaCien"]
    application_components: ["AC-ManazmentACenotvorba", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["sprava-cennikov 0.1.0 (proposed)", "AI-RecepcneRozhranie", "INT-008", "INT-009"]
    data_objects: ["DO-CennikATarify"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-004"]
    scenarios: ["SC-100..SC-127"]
    tests: []
  open_questions: ["N1..N7 (potvrdenie volieb návrhu)"]
```

## Navrhovaný výstup
- [sprava-cennikov.openapi.yaml](../spec/contracts/approved/sprava-cennikov.openapi.yaml): 7 operácií (zoznam, detail, vytvorenie, úprava, zmazanie, aktivácia, deaktivácia).
- [sprava-cennikov.mapping.yaml](../spec/contracts/approved/sprava-cennikov.mapping.yaml)
- [sprava-cennikov.approval.yaml](../spec/contracts/approved/sprava-cennikov.approval.yaml)

Event sa nenavrhuje (DEC-3). Nové ADR nevzniká.

## Validation results
- PASS: YAML súbory sa dajú načítať; všetky lokálne $ref sa rozložia; operationId sú jedinečné.
- PASS: každý scenár SC-100..127, rule BR-025..033 a QR-012..014 je priradený aspoň jednej operácii.
- PASS: použité ID (BR, QR, SC, INT, AC, AS, DO, LC, BP, BS, AI) existujú v textových podkladoch.
- PASS: súlad s policy (OpenAPI 3.1, kebab-case plural nouns, lowerCamelCase, problem-details, 401/403, bez retry a idempotency key).
- UNKNOWN: úplná validácia voči OpenAPI 3.1 schéme (validátor nie je nainštalovaný).
- Pravidlá, ktoré schéma nevynúti a musí ich vynútiť implementácia: od <= do, orezanie medzier, jedinečnosť typu izby, neprekrývanie aktívnych cenníkov, stavové prechody.
- Not applicable: breaking change (nový contract), deployable Artifact a privacy (DEC-21).

## Traceability summary
G-OptimalizaciaCienAVynosov → R-NastrojNaFlexibilnuSpravuCennikov → US-013..015 → BR-025..033, QR-012..014 → SC-100..127 → operácie contractu (INT-008/009, AS-SpravaCennikovAOptimalizaciaCien, AC-ManazmentACenotvorba, DO-CennikATarify). Testy a code neexistujú.

## Decision required / ADR
Žiadne DECISION REQUIRED. Na ľudské potvrdenie: N1..N7 (v mappingu) a schválenie verzie 0.1.0. ADR nevzniká.
