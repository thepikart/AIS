# DESIGN_CONTRACT report – R-AutomatickaAktualizaciaStavuIzby

Stav: **PROPOSED – čaká na ľudské schválenie.** Nič som neschválila ani nepresunula do `approved/`.

## Pochopenie úlohy
Navrhnúť proposed HTTP contract pre INT-003 a INT-004 (stav izby) podľa Accepted ADR-005 a approved contract design profilu.

## Režim a specification baseline
DESIGN_CONTRACT, specification baseline 0.2.0 (manifest: status `draft`), architektonický baseline B-01. Typ interface určuje ADR-005 / DEC-3: synchronous HTTP REST, bez eventov.

## Použité autoritatívne vstupy
- Textové: manifest.yaml, requirements.yaml (DEC-1..9, F13, F14), business-rules.yaml (BR-006..011), quality-requirements.yaml (QR-003, QR-004), interactions.yaml (INT-003/004), data-objects.yaml (DO-StavIzby), lifecycles.yaml (LC-DO-StavIzby), components.yaml, service-realization.yaml, actors-processes.yaml, stories US-003/004 a features, traceability.yaml, glossary.md, ADR-002/003/005, contract-design-profile.yaml, technology-context.yaml. Schválenie týchto súborov som neoverovala, preberám zápis `approved`/`reviewed_by`.
- Použitá policy: `contract-design-profile.yaml` (OpenAPI 3.1, kebab-case plural nouns, lowerCamelCase operationId, RFC 3339 UTC, problem-details, bez retry/idempotency key, X-Role, 401/403).
- Obrázky otvorené v tomto behu (B-01): service-realization (SR), application-usage (AU), application-structure (AST), application-cooperation (ACO), business-process-cooperation-02 (BPC02). **Neotvorené – UNKNOWN:** REQ, MOT, IS, TU, TECH, ORG, SC, BPC01/03/04, solution concept.

| Tvrdenie | Obrázok | Výsledok |
|---|---|---|
| Real-time stav izieb obsluhuje Aktualizáciu stavu izby; Pracovník údržby je priradený na Vykonanie údržby aj Aktualizáciu | SR, BPC02 | PASS |
| Vykonanie údržby → Aktualizácia stavu izby → Izba pripravená na ubytovanie; Aktualizácia pristupuje k Stavu izby; Aktualizácia nerealizuje Business Service | BPC02, SR | PASS |
| Údržba a servis pristupuje k Stavu izby a Údržbovej požiadavke; Aktuálny stav izieb agreguje tri komponenty; Recepčné rozhranie je súčasťou Hotelovej aplikácie | AST | PASS |
| Údržba a servis a Recepčné rozhranie (Hotelová aplikácia) v jednom systéme | AU, ACO | PASS (iba zobrazenie komponentov) |
| Real-time stav izieb v AU **chýba**; Aktualizáciu obsluhuje Správa rezervácií a check-in; Recepčné rozhranie spája tri iné služby | AU | rozpor – vedome rozhodnutý v DEC-4/ADR-005 (Accepted), neriešim |
| ACO zobrazuje Integračnú bránu (API Gateway) | ACO | ADR-003 hovorí „bez API Gateway“; contract `servers` neurčuje, na ľudskú pozornosť (O6) |

## Chýbajúce informácie alebo rozpory
Žiadna blokujúca DECISION REQUIRED otázka: API verzus event, vlastník dát, oprávnenia, error behavior, lifecycle, súbeh, audit aj rozsah čítania sú rozhodnuté (DEC-1..9, ADR-005, BR-006..011, QR-003/004). Otvorené body na schvaľovanie (nič som nedomýšľala):
- **O1 – Application Usage.** AU neukazuje AS-RealTimeStavIzieb ↔ AI-RecepcneRozhranie; základom je ADR-005 (DEC-4). Model to nepotvrdzuje.
- **O2 – BR-011 nemá scenár** (`scenarios: []`). Contract vynucuje 409 pre prehratý súbeh, ale nie je overiteľný scenárom. Návrh scenára dopĺňa človek / PREPARE_SPEC.
- **O3 – chýbajúce negatívne scenáre pre čítanie:** 403 (rola mimo dvoch actorov) a 503 pre INT-004 (QR-003 hovorí o INT-003 aj INT-004, SC-023 pokrýva iba zápis). Odpovede 403/503 sú v contracte podľa profilu a QR, ale bez scenára.
- **O4 – HTTP schéma autentifikácie** profil neurčuje; `securitySchemes` nie je definovaná (rovnako ako v servisne-tickety).
- **O5 – návrhové konvencie mimo profilu:** slovenské názvy (`/stavy-izieb`, `cisloIzby`, `cielovyStav`, `zmeneneKedy`); zápis ako `POST …/zmeny-stavu` s `201` (analogicky k approved servisne-tickety, hoci ide o posledný zápis, nie o vznik zdroja); `409` pre rovnaký stav aj prehratý súbeh (BR-008/BR-011 ich rozlišujú len ako zamietnutie); `400` pre neplatnú hodnotu; neexistuje `404` (BR-009: izba sa neoveruje); `info.version` `0.1.0-proposed`; `zmenil` je konštanta ACT-PracovnikUdrzby (DO-StavIzby.zmenil), zatiaľ čo recepčný nemôže zapisovať.
- **O6 – technologická cesta / `servers`:** base URL nie je v spec; ACO obsahuje API Gateway, ADR-003 ju nepoužíva. Deployable Artifact je not applicable (F13) – potvrdzuje človek.
- **O7 – SC-024 (BR-007)** nie je v tomto contracte; ticket stav izby nemení a approved servisne-tickety sa nemení. Overuje sa v IMPLEMENT/VERIFY.
- **O8 – schválenie vstupov:** manifest má `status: draft`; contract odkazuje na vstupy označené `approved` (Flóra), ich platnosť som neoverovala.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-AutomatickaAktualizaciaStavuIzby"
  specification_baseline: "0.2.0"
  reason: "Navrhnúť proposed HTTP contract pre INT-003 a INT-004"
  affected:
    goals: ["G-RealTimePrehladStavuIzieb"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]
    business_processes: ["BP-AktualizaciaStavuIzby"]
    business_services: []   # model nemá BS pre tento proces
    application_services: ["AS-RealTimeStavIzieb"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia", "ACOL-AktualnyStavIzieb"]
    interfaces_contracts: ["INT-003", "INT-004", "spec/contracts/proposed/stav-izby.openapi.yaml"]
    data_objects: ["DO-StavIzby"]
    technology_elements: []   # not applicable (F13) – potvrdí človek
    work_packages_deliverables: []
    decisions: ["ADR-003", "ADR-005"]
    scenarios: ["SC-018..SC-030"]
    tests: []
  open_questions: ["O1..O8"]
```

## Navrhovaný výstup
- `spec/contracts/proposed/stav-izby.openapi.yaml` – 3 operácie, bez eventov.
- `spec/contracts/proposed/stav-izby.mapping.yaml` – mapovanie na Requirement, AS, Component, rules, DO, scenarios.

| operationId | HTTP | Role | INT / AS | Rules | DO | Scenarios |
|---|---|---|---|---|---|---|
| zaznamenatStavIzby | POST /stavy-izieb/{cisloIzby}/zmeny-stavu | ACT-PracovnikUdrzby | INT-003 / AS-RealTimeStavIzieb | BR-006..011 | DO-StavIzby | SC-018, 019, 028; neg. 022, 023, 025, 026, 029 |
| zobrazitStavIzby | GET /stavy-izieb/{cisloIzby} | obe | INT-003, INT-004 / AS-RealTimeStavIzieb | BR-006, 009 | DO-StavIzby | SC-020, 021, 027; neg. 029 |
| zobrazitStavyIzieb | GET /stavy-izieb | obe | INT-003, INT-004 / AS-RealTimeStavIzieb | BR-006, 009 | DO-StavIzby | SC-030; neg. 029 |

Všetky: Requirement R-AutomatickaAktualizaciaStavuIzby, Component AC-UdrzbaAServis (vystavuje AI-RecepcneRozhranie), QR-003, QR-004, BP-AktualizaciaStavuIzby.

## Approval checklist (AGENTS.md §9)
| Podmienka | Výsledok |
|---|---|
| Operation má business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | PASS (O1: AU nezobrazuje väzbu na rozhranie) |
| Názvy podľa glossary | PASS; O5 – slovenské názvy polí a ciest na potvrdenie |
| Pozitívne aj relevantné negatívne scenarios | PASS pre SC-018..030 okrem O2, O3, O7 |
| Rules, invariants, lifecycle vynútiteľné | PASS (409/400, BR-009 default, BR-010 polia); BR-011 bez scenára |
| Authentication, authorization, audit, citlivé údaje | PASS (X-Role, 401/403, BR-010 rola a čas, `sensitive_data: false`); O4 |
| Error behavior, retry/idempotency | PASS (problem-details, bez retry a idempotency key) |
| Project policy dodržaná | PASS |
| Breaking changes | Not applicable (nový contract; approved servisne-tickety sa nemení) |
| DECISION REQUIRED uzavreté | PASS pre blokujúce; zostáva O1..O8 |

## Validation results
- PASS: žiadne tabulátory; všetkých 10 distinct `$ref` sa rozrieši; operationId sú unikátne a lowerCamelCase; cesty sú kebab-case plural; všetky použité SC/BR/QR/INT/DO existujú; SC-018..030 sú pokryté okrem SC-024 (O7, vysvetlené v mapping); BR-006..011 sú pokryté.
- UNKNOWN: formálna validácia YAML a OpenAPI 3.1 parserom (v prostredí chýba PyYAML ani validátor; kontrolovala som iba vlastnými kontrolami); obrázky REQ, MOT, IS, TU, TECH, ORG, SC, BPC01/03/04.
- FAIL: žiadny.

## Traceability summary
R-AutomatickaAktualizaciaStavuIzby → BP-AktualizaciaStavuIzby → AS-RealTimeStavIzieb → AC-UdrzbaAServis → DO-StavIzby; INT-003/INT-004 → operácie → BR-006..011, QR-003/004, SC-018..030 (podrobne v `stav-izby.mapping.yaml`). Návrh zmeny manifestu: žiadny. Návrh pre traceability: doplniť trasy `INT-003`/`INT-004` → `stav-izby` po schválení (robí človek).

## Decision required / ADR
Blokujúce DECISION REQUIRED: žiadne. Na rozhodnutie pri schvaľovaní: O1..O8 vyššie (O2 → Scenario, O3 → Scenario, O4 → Project policy, O5 → Contract, O6 → ADR/Contract). Nový ADR draft nepripravujem: ADR-005 (Accepted) pokrýva zodpovednosť, štýl aj rozhranie. Schválenie, verziu a presun do `spec/contracts/approved/` robí iba človek.
