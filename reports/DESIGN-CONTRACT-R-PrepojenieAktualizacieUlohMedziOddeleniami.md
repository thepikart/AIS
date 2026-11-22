# DESIGN_CONTRACT report – R-PrepojenieAktualizacieUlohMedziOddeleniami

Stav: **proposed contract sa nevytvoril – nie je potrebný.** Nič som neschválila ani nezmenila v `spec/contracts/`.

## Pochopenie úlohy
Navrhnúť proposed contract pre R-PrepojenieAktualizacieUlohMedziOddeleniami a každú operáciu alebo event namapovať na Requirement, Application Service, Component, rules, Data Objects a scenarios.

## Režim a specification baseline
DESIGN_CONTRACT, specification baseline 0.4.0 (manifest `status: draft`), architektonický baseline B-01.

## Použité autoritatívne vstupy
requirements.yaml (R-PrepojenieAktualizacieUlohMedziOddeleniami: DEC-1 A, DEC-2 A, DEC-3 B, scope_notes), business-rules.yaml (BR-001, BR-002, BR-006..BR-011), quality-requirements.yaml (QR-001..QR-005), interactions.yaml (INT-001..INT-004), components.yaml, service-realization.yaml, data-objects.yaml, glossary.md, traceability.yaml, approved contracty `servisne-tickety` 0.1.1 a `stav-izby` 0.1.0 (openapi, mapping, approval), contract-design-profile.yaml, ADR-002..005. Obrázky B-01 otvorené v tejto session: MOT, REQ, SC, ORG, SR, AU, AST, ACO, BPC02; neotvorené (UNKNOWN): BPC01/03/04, IS, TU, TECH. V tomto behu nepridávajú nič k contractu.

## Chýbajúce informácie alebo rozpory
Chýbajúce integračné ani business rozhodnutie nie je. Spec výslovne určuje:
- DEC-1 (A): Requirement je splnený existujúcimi Requirementmi; pridáva sa iba traceability a poznámka, **bez nových scenárov, rules, contractu a code**.
- DEC-2 (A): prepájajú sa Recepcia a Údržba (ACT-Recepcny, ACT-PracovnikUdrzby), práva podľa BR-001 a BR-002 bez zmeny; údržba zaznamenáva, recepcia číta, viditeľné pri najbližšom čítaní (QR-005, QR-003).
- DEC-3 (B): `realized_by` ostáva AS-SpravaUlohAPoziadaviekUdrzby; stavy izby a tickety pokrývajú ich vlastné Requirementy.
- scope_notes: nové oprávnenia, obojsmerné prepojenie, push, notifikácie, iné oddelenia a nové operácie sú mimo rozsahu.

Nový contract, operácia alebo event by odporoval DEC-1 a scope_notes. Zmena approved contractu je podľa AGENTS.md §6 ľudské rozhodnutie, ktoré človek nezvolil, preto som žiadny proposed súbor nevytvorila.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-PrepojenieAktualizacieUlohMedziOddeleniami"
  specification_baseline: "0.4.0"
  reason: "Overiť, či je potrebný nový contract; approved servisne-tickety 0.1.1 a stav-izby 0.1.0 sa nemenia (DEC-1)"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]
    actors_roles: ["ACT-Recepcny", "ACT-PracovnikUdrzby"]
    business_processes: ["BP-VykonanieUdrzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia (AI-RecepcneRozhranie)"]
    interfaces_contracts: ["INT-001", "INT-002", "servisne-tickety 0.1.1 (bez zmeny)", "stav-izby 0.1.0 (bez zmeny)"]
    data_objects: ["DO-UdrzbovaPoziadavka"]
    technology_elements: []
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: ["SC-001", "SC-007", "SC-014", "SC-020", "SC-021", "SC-030", "SC-033", "SC-034", "SC-035"]
    tests: []
  open_questions: []
```

## Navrhovaný výstup
Žiadny proposed contract. Informatívne mapovanie existujúcich scenárov Requirementu na approved operácie (nezapisuje sa do `spec/contracts/`):

| Scenario | Approved operácia | Contract | Role | Pokrýva Requirement (DEC-3) |
|---|---|---|---|---|
| SC-001 | `vytvoritServisnyTicket`, `zobrazitServisneTickety` | servisne-tickety | ACT-Recepcny, ACT-PracovnikUdrzby | R-EvidenciaServisnychTicketov (INT-001, BR-001, BR-002) |
| SC-007 | `zobrazitServisnyTicket` | servisne-tickety | ACT-Recepcny | R-EvidenciaServisnychTicketov (INT-001, BR-001) |
| SC-014 | `zobrazitServisneTickety` | servisne-tickety | ACT-PracovnikUdrzby | R-EvidenciaServisnychTicketov (INT-002, BR-002) |
| SC-020, SC-021 | `zobrazitStavIzby` | stav-izby | ACT-Recepcny, ACT-PracovnikUdrzby | R-AutomatickaAktualizaciaStavuIzby (INT-003/004, BR-006, QR-003; DO-StavIzby) |
| SC-030 | `zobrazitStavyIzieb` | stav-izby | ACT-Recepcny | R-AutomatickaAktualizaciaStavuIzby (INT-004, BR-006, BR-009, QR-003) |
| SC-033, SC-035 | `zmenitStavServisnehoTicketu` + `zobrazitServisnyTicket` | servisne-tickety | ACT-Recepcny, ACT-PracovnikUdrzby | R-RealTimeAktualizaciaUloh (INT-001/002, BR-001/002, QR-005) |
| SC-034 | `vytvoritServisnyTicket` + `zobrazitServisneTickety` | servisne-tickety | ACT-PracovnikUdrzby | R-RealTimeAktualizaciaUloh (INT-002, BR-002, QR-005) |

Component pre všetky: AC-UdrzbaAServis, vystavuje AI-RecepcneRozhranie (ADR-003, ADR-005). Práva zodpovedajú DEC-2 a BR-001/BR-002/BR-006 (údržba zapisuje, recepcia iba číta), nedostupnosť rieši `503` (QR-001, QR-003).

## Validation results
- PASS: všetky operácie z tabuľky existujú v approved contractoch a ich `x-scenarios`/mapping uvádzajú SC-001, 007, 014 (servisne-tickety) a SC-020, 021, 030 (stav-izby); SC-033..035 sú pokryté mimo mappingu podľa DEC-5 (B) pri R-RealTimeAktualizaciaUloh. ID R-PrepojenieAktualizacieUlohMedziOddeleniami, INT-001..004, AS-SpravaUlohAPoziadaviekUdrzby, DO-UdrzbovaPoziadavka, BR-001/002/006, QR-003/005 existujú.
- UNKNOWN: formálna validácia YAML/OpenAPI (nástroj nie je k dispozícii); ORG-nezávislá väzba „oddelenia“ je textová (glossary), nie z modelu; BPC01/03/04, IS, TU, TECH neotvorené.
- FAIL: žiadny.

## Traceability summary
R-PrepojenieAktualizacieUlohMedziOddeleniami → AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis; → INT-001/INT-002 → approved `servisne-tickety` 0.1.1; stav izby cez R-AutomatickaAktualizaciaStavuIzby → approved `stav-izby` 0.1.0; → 9 existujúcich scenárov s existujúcimi acceptance testami. Návrh zmeny manifestu: žiadny.

## Decision required / ADR
DECISION REQUIRED: žiadne. ADR draft nie je potrebný. Ďalší krok (voliteľný): VERIFY_CHANGE na kontrolu traceability a pokrytia; IMPLEMENT_CHANGE nie je potrebný (DEC-1: bez code).
