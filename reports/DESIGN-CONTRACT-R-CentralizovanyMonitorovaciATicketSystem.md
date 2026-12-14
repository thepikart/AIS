# DESIGN_CONTRACT report – R-CentralizovanyMonitorovaciATicketSystem

Stav: **approved** 0.1.0 (Adriana, 2026-12-14), spec/contracts/approved/it-tickety.approval.yaml.

## Pochopenie úlohy
Navrhnúť contract pre kontrolu dostupnosti a prácu s IT ticketmi a namapovať každú operáciu.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.12.0, architektonický baseline B-02.

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..9), actors-processes, service-realization, data-objects (DO-ITTicket), lifecycles (LC-DO-ITTicket), business-rules (BR-066..073), quality-requirements (QR-026, QR-027), US-026, US-027 a features, contract-design-profile.yaml, ADR-012, approved contracts servisne-tickety a statny-portal (vzor).

| Obrázok (manifest: approved, Adriana) | Použitá väzba |
|---|---|
| B-01-requirements-realization | Monitoring systému realizuje Requirement |
| B-01-technology-usage | Monitorovací systém realizuje Monitoring systému; ten obsluhuje Hotelovú aplikáciu a Integračnú bránu |
| B-01-technology | Monitorovací systém je na Aplikačnom serveri |
| B-02-solution-concept, B-01-application-cooperation, B-02-application-usage | Zobrazujú sledované komponenty; monitoring, IT ticket ani s nimi spojenú službu či tok nezobrazujú, takže návrhu neodporujú |

## Chýbajúce informácie alebo rozpory
Blokujúce rozhodnutie nechýba. Z obrázkov sa nedá overiť a neodhaduje sa protokol, smer a interval kontroly (ADR-012).

Voľby v návrhu, ktoré specification výslovne neurčuje (potvrdia sa schválením):

| # | Voľba |
|---|---|
| N1 | Kontrola dostupnosti nie je HTTP operácia a nemá rolu; kto a kedy ju spúšťa, sa neurčuje. |
| N2 | Cesty GET a POST /it-tickety a POST /it-tickety/{idTicketu}/vyriesenia; čítanie jedného ticketu nie je (DEC-6 ho nežiada). |
| N3 | „Kto“ v zázname je rola z X-Role alebo „monitoring“, nie konkrétna osoba. |
| N4 | Popis iba z medzier je prázdny (400). Dĺžka popisu nie je obmedzená. |
| N5 | Vyriešenie je bez tela; neprázdne telo je 400. Poradie chýb 401, 403, 400, 404, 409; potom 503. |
| N6 | Zoznam bez filtra, poradia a stránkovania. |
| N7 | Text popisu automatického ticketu contract neurčuje. |

Obmedzenia:
- Pre IT tickety sa spôsob prihlásenia neurčuje (contract-design-profile, security.it_tickets, schválené: Adriana, 2026-12-14); candidate code iba číta X-Role.
- Monitorovací systém je podľa Technology view na tom istom Aplikačnom serveri ako hosting aplikácie; pri výpadku servera ticket nevznikne.
- In-memory úložisko: po reštarte sa tickety stratia.
- Časový limit odpovede cieľa sa neurčuje.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-CentralizovanyMonitorovaciATicketSystem"
  specification_baseline: "0.12.0"
  reason: "Navrhnúť contract monitoringu a IT ticketov"
  affected:
    goals: ["G-IntegrovanaNonstopPodpora"]
    actors_roles: ["ROLE-DevOpsCloudInzinier"]
    business_processes: []        # not applicable (DEC-4)
    business_services: []         # not applicable (DEC-4)
    application_services: []      # not applicable (DEC-4)
    application_components: ["AC-HotelovaAplikacia", "AC-IntegracnaBrana"]   # sledované ciele, bez zmeny
    interfaces_contracts: ["it-tickety 0.1.0 (approved)", "monitorovanie 0.1.0 (approved)"]
    data_objects: ["DO-ITTicket"]
    technology_elements: ["TS-MonitoringSystemu", "SSW-MonitorovaciSystem", "NODE-AplikacnyServer"]
    work_packages_deliverables: []
    decisions: ["ADR-012"]
    scenarios: ["SC-232..SC-246"]
    tests: []
  open_questions: []
```

## Navrhovaný výstup
- spec/contracts/approved/it-tickety.openapi.yaml
- spec/contracts/approved/monitorovanie.interface.yaml
- spec/contracts/approved/it-tickety.mapping.yaml

## Validation results

| Kontrola | Výsledok |
|---|---|
| Syntax všetkých YAML v spec (51 súborov) | PASS |
| `$ref` v OpenAPI sa dajú vyriešiť | PASS |
| Validácia proti schéme OpenAPI 3.1 | UNKNOWN (validátor nie je nainštalovaný) |
| Operácie v OpenAPI zodpovedajú mappingu, operationId sa nezrážajú | PASS |
| SC-232..246, BR-066..073, QR-026, QR-027 sú v mappingu | PASS |

Approval checklist (AGENTS kap. 9):

| Podmienka | Výsledok |
|---|---|
| Business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | not applicable (DEC-4, schválená výnimka) |
| Názvy podľa glossary | PASS |
| Pozitívne a negatívne scenarios | PASS |
| Rules a lifecycle overiteľné | PASS |
| Authentication, authorization, audit, citlivé údaje | PASS s obmedzením vyššie |
| Error, retry, idempotency | PASS |
| Project policy | PASS |
| Breaking changes | not applicable (nový contract) |
| Otvorené DECISION REQUIRED | žiadne |

## Traceability summary
G-IntegrovanaNonstopPodpora ← R ← TS-MonitoringSystemu ← SSW-MonitorovaciSystem. US-026 → skontrolovatDostupnost, zistitDostupnost → SC-232..237. US-027 → zobrazitItTickety, vytvoritItTicket, vyriesitItTicket → SC-238..246. Operácie sa doplnia do traceability.yaml pri IMPLEMENT_CHANGE.

## Decision required / ADR
Žiadne nové rozhodnutie ani ADR. Contract 0.1.0 vrátane N1..N7 je schválený (Adriana, 2026-12-14).
