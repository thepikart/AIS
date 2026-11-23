# DESIGN_CONTRACT report – R-InteraktivnyKalendarObsadenosti

Stav: **PROPOSED** – nič nie je schválené. Contract čaká na ľudské schválenie; AI ho nepresúva do `spec/contracts/approved/`.

## Pochopenie úlohy
Navrhnúť HTTP contract pre INT-005 (kalendár obsadenosti, detail izby a dňa, check-in, check-out) podľa approved architecture a contract-design-profile.yaml. INT-006 nový contract nepotrebuje (DEC-12, ADR-006).

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.5.0, B-01. Pracovný strom má neuložené zmeny (DEC-17, DEC-18, ADR-006, BR-012..018, QR-006..008, LC-DO-ZaznamRezervacie, US-007..010, SC-036..069, traceability). Zápis `approved` preberám bez overenia schválenia (nemajú `reviewed_by`).

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..18), actors-processes, service-realization, components, data-objects, interactions, lifecycles, business-rules, quality-requirements, glossary, stories a features US-007..010, ADR-003..006, contract-design-profile.yaml, approved contract stav-izby 0.1.0 (nemenený). Obrázky B-01 SR, AU, AST, REQ, BPC01, IS, ACO otvorené v PREPARE_SPEC (súbory nezmenené): AU – AS-SpravaRezervaciiACheckIn je pripojená na Recepčné rozhranie; SR – obsluhuje BP-CheckIn a BP-CheckOut; REQ – realizuje Requirement. Neotvorené (UNKNOWN): MOT, SC, TECH, TU, ORG, BPC02–04.

## Chýbajúce informácie alebo rozpory
Žiadna blokujúca otázka; DECISION REQUIRED nevzniká. Otvorené potvrdenia O1..O4 sú v `kalendar-obsadenosti.approval-checklist.yaml`:
- O1: prednosť kódov 409 a 503 pri check-ine, ak je rezervácia už Ubytovana a stav izieb nedostupný.
- O2: názvy ciest.
- O3: rozšírenie `dovod` v problem-details pre SC-054.
- O4: detail izby a dňa obsahuje `blokovana` a z toho vyplývajúce 503; kalendár vracia všetky dni obdobia pre každú izbu.

Rozdiely voči modelu, nezmenené: väzba AC-RecepciaARezervacie → AC-UdrzbaAServis nie je v ACO ani AST (rozhodnuté DEC-5, DEC-12, ADR-006); BO-HlasenieSpobytu ostáva v BPC01 (DEC-16: mimo rozsahu). Medzery v scenároch (UNKNOWN): 401 a 403 pre detail a check-out, 400 pre detail, 503 pre detail a check-out, BR-016 pre check-out (mapping `coverage_gaps`).

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-InteraktivnyKalendarObsadenosti"
  specification_baseline: "0.5.0"
  reason: "Navrhnúť contract INT-005 po DEC-12..18 a ADR-006"
  affected:
    goals: ["G-PrehladBlokovanychAObsadenychIzieb"]
    actors_roles: ["ACT-Recepcny"]
    business_processes: ["BP-CheckIn", "BP-CheckOut"]
    business_services: []
    application_services: ["AS-SpravaRezervaciiACheckIn", "AS-RealTimeStavIzieb"]
    application_components: ["AC-RecepciaARezervacie", "AC-UdrzbaAServis", "AI-RecepcneRozhranie"]
    interfaces_contracts: ["kalendar-obsadenosti 0.1.0 (proposed)", "stav-izby 0.1.0 (approved, bez zmeny)"]
    data_objects: ["DO-ZaznamRezervacie", "DO-StavIzby"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-003", "ADR-004", "ADR-005", "ADR-006"]
    scenarios: ["SC-036..SC-069"]
    tests: []
  open_questions: ["O1", "O2", "O3", "O4"]
```

## Navrhovaný výstup
V `spec/contracts/proposed/`:
- `kalendar-obsadenosti.openapi.yaml` (OpenAPI 3.1, 0.1.0),
- `kalendar-obsadenosti.mapping.yaml`,
- `kalendar-obsadenosti.approval-checklist.yaml`.

| operationId | HTTP | Kódy | Scenáre |
|---|---|---|---|
| zobrazitKalendarObsadenosti | GET /obsadenosti-izieb?od&do | 200, 400, 401, 403, 503 | SC-036..048 |
| zobrazitDetailIzbyADna | GET /obsadenosti-izieb/{cisloIzby}/dni/{datum} | 200, 400, 401, 403, 503 | SC-049..051 |
| zapisatCheckIn | POST /rezervacie/{idRezervacie}/zapisy-check-inu | 201, 401, 403, 404, 409, 503 | SC-052..062 |
| zapisatCheckOut | POST /rezervacie/{idRezervacie}/zapisy-check-outu | 201, 401, 403, 404, 409, 503 | SC-063..069 |

Všetky operácie: rola ACT-Recepcny, bez údajov hosťa, bez retry a idempotency key. Events: žiadne (DEC-7, DEC-16).

## Validation results
- PASS: YAML sa načíta (PyYAML), všetkých 20 `$ref` sa rozrieši, 4 jedinečné operationId, path parametre sú deklarované.
- PASS: mapping je zhodný s `x-*` poľami contractu (pravidlá, QR, interakcie, AS, Data Objects).
- PASS: všetky použité ID existujú v autoritatívnych súboroch; všetkých 34 scenárov SC-036..069 z requirements.yaml je v mapping a vo features.
- PASS: dodržaná policy (OpenAPI 3.1, kebab-case plural cesty, lowerCamelCase operationId, problem-details, RFC 3339, X-Role 401 a 403).
- UNKNOWN: formálna validácia OpenAPI 3.1 (nástroj `openapi-spec-validator` nie je k dispozícii).
- UNKNOWN: schválenie DEC-1..18 človekom; neotvorené views.
- Not applicable: breaking change (nový contract); technológia a deployable Artifact (DEC-8).

## Traceability summary
R-InteraktivnyKalendarObsadenosti → INT-005, INT-006 → AS-SpravaRezervaciiACheckIn (AC-RecepciaARezervacie), AS-RealTimeStavIzieb (AC-UdrzbaAServis, čítanie cez approved stav-izby) → DO-ZaznamRezervacie, DO-StavIzby → BR-012..018, QR-006..008, LC-DO-ZaznamRezervacie → SC-036..069. Traceability.yaml neobsahuje riadky pre `kalendar-obsadenosti` ani pre `tests`; ich doplnenie po schválení je na človeku (návrh: INT-005 → kalendar-obsadenosti, operácia → SC).

## Decision required / ADR
DECISION REQUIRED nevzniká. Nový ADR nie je potrebný (ADR-006 pokrýva INT-006). Človek má rozhodnúť o schválení contractu a o O1..O4, prípadne doplniť scenáre z `coverage_gaps`.
