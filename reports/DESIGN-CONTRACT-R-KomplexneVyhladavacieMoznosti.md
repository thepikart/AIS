# DESIGN_CONTRACT report – R-KomplexneVyhladavacieMoznosti

Stav: **PROPOSED** – nič nie je schválené. Contract čaká na ľudské schválenie; AI ho nepresúva do `spec/contracts/approved/`.

## Pochopenie úlohy
Navrhnúť HTTP contract pre INT-007 (vyhľadávanie rezervácií) podľa approved architecture a contract-design-profile.yaml.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.6.0, B-01. Pracovný strom má neuložené zmeny (DEC-10..16, BR-019..023, QR-009..011, US-011..012, SC-079..098). Requirement, INT-007 aj BP-PrijatieRezervacie majú v spec stav approved.

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..16), actors-processes, service-realization, components, data-objects, interactions, business-rules, quality-requirements, glossary, US-011..012 a features, contract-design-profile.yaml, architecture-context.yaml, approved contract kalendar-obsadenosti 0.1.0 (vzor, nemenený).
Obrázky B-01 otvorené v PREPARE_SPEC (súbory nezmenené): AU (AS-VyhladavanieRezervacii pripojená na Recepčné rozhranie), AST (AC-RecepciaARezervacie pristupuje k Profil hosťa a Záznam rezervácie), IS, SR (obsluhuje Prijatie rezervácie). Neotvorené (UNKNOWN): REQ, SC, BPC01, ACO, TECH, TU, MOT, ORG, BPC02–04; ich obsah beriem z textového záznamu.

## Chýbajúce informácie alebo rozpory
Blokujúca otázka nevznikla; DECISION REQUIRED neuvádzam. API verzus event je rozhodnuté (DEC-7). Zostávajú len voľby návrhu na potvrdenie (N1..N6 v mappingu a checkliste), najmä:
- N3: spec neurčuje samostatný `od` alebo `do`; návrh je 400.
- N4: meno hosťa (osobný údaj) je v query reťazci GET; alternatíva je POST s telom.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-KomplexneVyhladavacieMoznosti"
  specification_baseline: "0.6.0"
  reason: "Navrhnúť contract INT-007 po DEC-10..16"
  affected:
    goals: ["G-ZrychleneVyhladavacieProcesy"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-PrijatieRezervacie"]
    business_services: ["BS-SpravaRezervacii"]
    application_services: ["AS-VyhladavanieRezervacii"]
    application_components: ["AC-RecepciaARezervacie", "AI-RecepcneRozhranie", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["vyhladavanie-rezervacii 0.1.0 (proposed)"]
    data_objects: ["DO-ZaznamRezervacie", "DO-ProfilHosta"]
    technology_elements: []   # not applicable podľa DEC-8, potvrdenie človekom
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: ["SC-079..SC-098"]
    tests: []
  open_questions: ["N1..N6 (potvrdenie návrhu)"]
```

## Navrhovaný výstup
- [vyhladavanie-rezervacii.openapi.yaml](spec/contracts/proposed/vyhladavanie-rezervacii.openapi.yaml): jedna operácia `vyhladatRezervacie`, `GET /rezervacie` s query parametrami idRezervacie, cisloIzby, od, do, stav, menoHosta; odpovede 200, 400, 401, 403, 503.
- [vyhladavanie-rezervacii.mapping.yaml](spec/contracts/proposed/vyhladavanie-rezervacii.mapping.yaml): mapovanie na Requirement, AS, Component, BP, BS, rules, QR, DO a scenarios SC-079..098.
- [vyhladavanie-rezervacii.approval-checklist.yaml](spec/contracts/proposed/vyhladavanie-rezervacii.approval-checklist.yaml): podklad pre schválenie, `approved_by: null`.
Event sa nenavrhuje (DEC-7). Nové ADR nevzniká (DEC-7).

## Validation results
- PASS: YAML je syntakticky validný, OpenAPI 3.1.0, všetkých 14 `$ref` sa rozloží.
- PASS: všetky použité ID (BR, QR, INT, AC, AS, DO, BP, BS, AI) existujú v spec.
- PASS: každý z 20 scenárov SC-079..098 je v mappingu a v `.feature` súboroch, žiadny nie je navyše.
- PASS: contract je v súlade s policy (OpenAPI 3.1, kebab-case plural noun, lowerCamelCase, problem-details, X-Role 401/403, bez retry a idempotency key).
- PASS: contract nezávisí od stav-izby ani AC-UdrzbaAServis (SC-098, BR-020).
- UNKNOWN: kompletná OpenAPI schema validácia nástrojom (nebol použitý); obrázky REQ, SC, ACO a ďalšie neotvorené.
- Not applicable: breaking change (nový contract), deployable Artifact.

## Traceability summary
G-ZrychleneVyhladavacieProcesy → R-KomplexneVyhladavacieMoznosti → US-011/012 → BR-019..023, QR-009..011 → SC-079..098 → `vyhladatRezervacie` (INT-007, AS-VyhladavanieRezervacii, AC-RecepciaARezervacie, DO-ZaznamRezervacie, DO-ProfilHosta). Testy a code zatiaľ neexistujú.

## Decision required / ADR
Žiadne DECISION REQUIRED. Na ľudské potvrdenie: N1..N6 a schválenie verzie 0.1.0. ADR nevzniká; stav nemením.
