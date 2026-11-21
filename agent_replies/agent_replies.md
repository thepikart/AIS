## Pochopenie úlohy
Pripraviť draft chýbajúcich specifications pre R-EvidenciaServisnychTicketov. Nič neschvaľujem a negenerujem žiadny contract ani code.

## Režim a specification baseline
PREPARE_SPEC, spec 0.1.0, architektonický baseline B-01.

## Použité autoritatívne vstupy
Čítal som `manifest.yaml`, requirements, actors-processes, components, service-realization, interactions, data-objects, glossary a technology-context. Prázdne boli business-rules, quality-requirements, lifecycles, US-001 a jeho feature, policy, deployment, traceability, GAP, reuse a implementation-context.

Obrázky B-01 som neotvoril. Údaje o modeli pochádzajú len z `architecture-context.yaml`. Ten je spolu s obrázkami v stave `draft` a `reviewed_by: null`, takže je neoverený.

## Chýbajúce informácie alebo rozpory
- **Application Usage:** v spec chýba väzba AS-ServisneTickety → BP-ZaevidovaniePoziadavky, hoci v Service Realization view kontextu existuje.
- **Service Realization:** service-realization.yaml viaže AS-ServisneTickety na BP-VykonanieUdrzby, ale podľa SR view tento servis obsluhuje BP-ZaevidovaniePoziadavky.
- **Hranice Requirementov:** nie je určený rozdiel voči AS-SpravaUlohAPoziadaviekUdrzby a R-CentralizovanyMonitorovaciATicketSystem.
- **Aplikačná vrstva:** INT-001 má `communication_style: undecided`. DO-UdrzbovaPoziadavka nemá `owner_component` ani `sensitive_data`.
- **Pravidlá a kvalita:** chýbajú business rules, lifecycle, scenarios, security, audit a privacy, ADR a project policy.
- **Technológia:** technology-context uvádza PostgreSQL, ale Information Structure view kontextu spája údržbovú požiadavku s artefaktom `hotel.db`. Nezhoda nie je vysvetlená.

## Impact analysis
Je v drafte, v sekcii 3.

## Navrhovaný výstup
Draft je v `DRAFT-R-EvidenciaServisnychTicketov.md`. Obsahuje inventár kontextu, 2 user stories a 5 Gherkin scenarios (3 negatívne). Stavy, povinné údaje a oprávnenia sú v scenároch ponechané ako otvorené `<…>`. Pravidlá a lifecycle som nenavrhol, lebo ich spec neurčuje.

## Validation results
- **PASS:** použité ID existujú v spec súboroch alebo v architecture-context.yaml.
- **UNKNOWN:** súlad s obrázkami a s natívnym modelom, quality, security, audit, privacy, ADR a policy.

## Traceability summary
R-EvidenciaServisnychTicketov → G-AutomatizaciaHotelovychProcesov a G-CentralizaciaUdajovAUloh → ACT-Recepcny a ACT-PracovnikUdrzby → BP-ZaevidovaniePoziadavky a BP-VykonanieUdrzby → AS-ServisneTickety → AC-UdrzbaAServis → DO-UdrzbovaPoziadavka → SC-DRAFT-001 až 005.

## Decision required / ADR
Contract a code závislé od týchto otázok negenerujem. Plné formuláty sú v drafte.

| ID | Čo treba rozhodnúť | Kam zapísať |
|---|---|---|
| DEC-01 | HTTP API alebo event pre INT-001 | Contract, ADR, interactions.yaml |
| DEC-02 | Stavy a prechody ticketu | lifecycles.yaml, Rule |
| DEC-03 | Povinné údaje ticketu a identifikácia izby | Data Object, Rule |
| DEC-04 | Oprávnenia, authentication a audit | Rule, Quality requirement, Project policy |
| DEC-05 | Vlastník DO-UdrzbovaPoziadavka | data-objects.yaml |
| DEC-06 | Service Realization a rozsah AS-ServisneTickety | Requirement, service-realization.yaml |
| DEC-07 | Technológia a error behavior (nedostupnosť, opakovanie, súbeh) | Project policy, ADR, Quality requirement |

ADR zatiaľ nepripravujem, lebo závisí od DEC-01 a DEC-07. Zmenu manifestu nenavrhujem.