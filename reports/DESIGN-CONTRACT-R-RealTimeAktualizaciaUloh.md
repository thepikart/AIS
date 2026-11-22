# DESIGN_CONTRACT report – R-RealTimeAktualizaciaUloh

Stav: **proposed contract sa nevytvoril – nie je potrebný.** Nič som neschválila ani nezmenila v `spec/contracts/`.

## Pochopenie úlohy
Navrhnúť proposed contract pre R-RealTimeAktualizaciaUloh a každú operáciu alebo event namapovať na Requirement, Application Service, Component, rules, Data Objects a scenarios.

## Režim a specification baseline
DESIGN_CONTRACT, specification baseline 0.3.0 (manifest `status: draft`), architektonický baseline B-01.

## Použité autoritatívne vstupy
requirements.yaml (R-RealTimeAktualizaciaUloh, DEC-1..DEC-5), quality-requirements.yaml (QR-001, QR-002, QR-005), business-rules.yaml (BR-001, BR-002), interactions.yaml (INT-001, INT-002), components.yaml, service-realization.yaml, data-objects.yaml, lifecycles.yaml, stories US-005/US-006 a features (SC-033, SC-034, SC-035), ADR-002/003/004, contract-design-profile.yaml, approved `servisne-tickety` 0.1.1 (openapi, mapping, approval), traceability.yaml. Obrázky B-01 otvorené v tejto session: MOT, REQ, SR, AU, AST, ACO, BPC02; ostatné neotvorené (UNKNOWN). Ich obsah v tomto behu nepridáva nič k contractu.

## Chýbajúce informácie alebo rozpory
Chýbajúce integračné ani business rozhodnutie nie je. Spec výslovne určuje:
- DEC-2 (A): „real-time“ = viditeľnosť pri najbližšom čítaní, synchronous REST, bez push, bez brokera, nový ADR nevzniká.
- DEC-5 (B): approved contract `servisne-tickety` 0.1.1 a jeho mapping sa nemenia; SC-033..035 overujú acceptance testy a traceability.
- scope_notes: nové operácie, oprávnenia ani stavy ticketu sú mimo rozsahu; platí BR-001..BR-005 a LC-DO-UdrzbovaPoziadavka.

Nový contract, operácia ani event by teda contradiktoval DEC-5 a scope_notes. Zmena approved contractu je podľa AGENTS.md §6 ľudské rozhodnutie a človek ju zamietol, preto som žiadny proposed súbor nevytvorila.

Zaznamenané, nie opravené:
- DEC-4 (A): REQ view nezobrazuje AS-ServisneTickety → R-RealTimeAktualizaciaUloh; rozdiel oproti B-01 je zámerne prijatý v DEC-4.
- `approval.yaml` k `servisne-tickety` má `specification_version: 0.1.0`, aktuálny baseline je 0.3.0; zmena contractu nenastala, preto nejde o rozpor, iba o poznámku pre IMPLEMENT_CHANGE.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-RealTimeAktualizaciaUloh"
  specification_baseline: "0.3.0"
  reason: "Overiť, či je potrebný nový contract; approved servisne-tickety 0.1.1 sa podľa DEC-5 nemení"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]
    business_processes: ["BP-VykonanieUdrzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-ServisneTickety", "AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-001", "INT-002", "servisne-tickety 0.1.1 (approved, bez zmeny)"]
    data_objects: ["DO-UdrzbovaPoziadavka"]
    technology_elements: []   # not applicable, zapísané v technology-context.yaml
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: ["SC-033", "SC-034", "SC-035"]
    tests: []
  open_questions: []
```

## Navrhovaný výstup
Žiadny proposed contract. Informatívne mapovanie scenárov na existujúce approved operácie (nezapisuje sa do `spec/contracts/`, neznamená zmenu approved mappingu):

| Scenario | Predpoklad | Čítanie (pozorovateľný výsledok) | Role | INT / AS | Rules / QR | DO |
|---|---|---|---|---|---|---|
| SC-033 | `zmenitStavServisnehoTicketu` (Nahlasena → Prijata) | `zobrazitServisnyTicket`: `stav = Prijata` | ACT-Recepcny | INT-001 / AS-ServisneTickety | BR-001, QR-005 | DO-UdrzbovaPoziadavka |
| SC-034 | `vytvoritServisnyTicket` | `zobrazitServisneTickety`: nový ticket so `stav = Nahlasena` | ACT-PracovnikUdrzby | INT-002 / AS-SpravaUlohAPoziadaviekUdrzby | BR-002, QR-005 | DO-UdrzbovaPoziadavka |
| SC-035 | `zmenitStavServisnehoTicketu` (Nahlasena → Prijata) | `zobrazitServisnyTicket`: `stav = Prijata` | ACT-PracovnikUdrzby | INT-002 / AS-SpravaUlohAPoziadaviekUdrzby | BR-002, QR-005 | DO-UdrzbovaPoziadavka |

Component pre všetky: AC-UdrzbaAServis, vystavuje AI-RecepcneRozhranie (ADR-003). Nedostupnosť rieši approved `503` a QR-001 (SC-011, SC-016), prístup QR-002 (SC-017), oprávnenia `403`/`401` (SC-005, SC-009).

## Validation results
- PASS: approved contract obsahuje všetky potrebné operácie (`vytvoritServisnyTicket`, `zobrazitServisneTickety`, `zobrazitServisnyTicket`, `zmenitStavServisnehoTicketu`); `x-authorization-roles` pre oba čítania zahŕňa ACT-Recepcny aj ACT-PracovnikUdrzby; odpoveď `ServisnyTicket` obsahuje `stav`; synchronous REST podľa ADR-002/003 zodpovedá DEC-2; požadované pozorovateľné výsledky SC-033..035 sa dajú vyjadriť bez zmeny contractu.
- PASS: ID R-RealTimeAktualizaciaUloh, QR-005, SC-033..035, INT-001/002, AS-ServisneTickety, AS-SpravaUlohAPoziadaviekUdrzby, DO-UdrzbovaPoziadavka existujú.
- UNKNOWN: správanie implementácie voči SC-033..035 (acceptance testy zatiaľ neexistujú; patrí IMPLEMENT_CHANGE); formálna validácia YAML/OpenAPI (nástroj nie je k dispozícii); ORG, SC, BPC01/03/04, IS, TU, TECH neotvorené.
- FAIL: žiadny.

## Traceability summary
R-RealTimeAktualizaciaUloh → AS-ServisneTickety / AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis → DO-UdrzbovaPoziadavka; INT-001/INT-002 → approved `servisne-tickety` 0.1.1 (bez zmeny) → QR-005 → SC-033, SC-034, SC-035. Test vetva (acceptance testy SC-033..035) chýba a patrí IMPLEMENT_CHANGE. Návrh zmeny manifestu: žiadny.

## Decision required / ADR
DECISION REQUIRED: žiadne. ADR draft nie je potrebný (ADR-002/003/004 platia). Ďalší krok: IMPLEMENT_CHANGE s approved contractom `servisne-tickety` 0.1.1 (iba acceptance testy pre SC-033..035, prípadne minimálna zmena code, ak testy odhalia rozdiel).
