# DESIGN_CONTRACT report – R-PrepojenieSoStatnymPortalomEFaktur

Stav: report návrhu. **Aktualizácia 2026-12-14:** contract 0.1.0 vrátane N1..N8 schválil človek a je v `spec/contracts/approved/` (e-faktury.approval.yaml). U1 je uzavreté (DEC-12, nič sa nepreberá), deployment je `not applicable`. Text nižšie opisuje stav pri návrhu.

## Pochopenie úlohy
Navrhnúť contract pre INT-019 až INT-021 a namapovať každú operáciu.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.11.0, B-02.

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..11), actors-processes, service-realization, components, data-objects, interactions, lifecycles, business-rules (BR-038, BR-060..065), quality-requirements (QR-024, QR-025), US-024, US-025 a features, contract-design-profile.yaml, ADR-004, ADR-011, approved contracts fakturacia a parovanie-platieb (vzor).

| Obrázok (manifest: approved, Adriana) | Použitá väzba |
|---|---|
| B-01-requirements-realization | Integračná brána realizuje Requirement |
| B-02-solution-concept | Fakturácia realizuje Automatickú fakturáciu a obsluhuje Bránu („e-faktúry“); Brána obsluhuje Štátny portál |
| B-02-service-realization | Automatická fakturácia obsluhuje Vyúčtovanie a fakturáciu; proces realizuje Synchronizáciu s externými systémami |
| B-01-application-structure | Fakturácia pristupuje k Účtovnému dokladu, portál k Daňovému výkazu |
| B-02-application-usage, B-01-application-cooperation | Platobný terminál realizuje Rozhranie terminálu; Flow z terminálu k portálu |
| B-01-technology | Server portálu e-faktúr je spojený s Internetom |

## Chýbajúce informácie alebo rozpory
Z obrázkov sa **nedá overiť** a neodhaduje sa:
- väzba Automatickej fakturácie na Rozhranie terminálu (opiera sa o DEC-4 a DEC-5),
- rozhranie, protokol a služba štátneho portálu (ADR-011 ich neurčuje).

Ďalšie:
- U1: prevzatie building blocku pre server portálu nie je rozhodnuté. Contract žiadny nepreberá, ale schváliť ho možno až po uzavretí (AGENTS kap. 6 a 9).
- N4 nie je zapísané v DEC-10.
- Pred implementáciou treba potvrdiť deployment `not applicable`.
- In-memory úložisko (ADR-004): po reštarte sa stratí stav odoslania a číslovanie faktúr začne znova, takže portál by novú faktúru s rovnakým číslom považoval za už prijatú. Pre candidate code prijateľné, pre prevádzku nie.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-PrepojenieSoStatnymPortalomEFaktur"
  specification_baseline: "0.11.0"
  reason: "Navrhnúť contract INT-019 až INT-021"
  affected:
    goals: ["G-EvidenciaFakturSFS"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik", "ACT-StatnaSpravaActor"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-SynchronizaciaSExternymiSystemami"]
    application_services: ["AS-AutomatickaFakturacia"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-IntegracnaBrana", "AC-StatnyPortalEFaktur", "AC-PlatobnyTerminal"]
    interfaces_contracts: ["e-faktury 0.1.0 (proposed)", "statny-portal 0.1.0 (proposed)", "AI-RozhranieTerminalu", "INT-019", "INT-020", "INT-021"]
    data_objects: ["DO-UctovnyDoklad", "DO-DanovyVykaz"]
    technology_elements: ["NODE-ServerPortaluEFaktur"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-011"]
    scenarios: ["SC-219..SC-231"]
    tests: []
  open_questions: ["U1", "N1..N8"]
```

## Navrhovaný výstup
- [e-faktury.openapi.yaml](../spec/contracts/approved/e-faktury.openapi.yaml): odoslatEFakturu, zobrazitStavOdoslania.
- [statny-portal.interface.yaml](../spec/contracts/approved/statny-portal.interface.yaml): port na portál.
- [e-faktury.mapping.yaml](../spec/contracts/approved/e-faktury.mapping.yaml): mapovanie, voľby N1..N8, U1.

Event sa nenavrhuje (DEC-8). Approved contract fakturacia sa nemení. Nové ADR nevzniká.

## Validation results
- PASS: všetkých 47 YAML súborov v spec/ sa dá načítať.
- PASS: lokálne $ref sa rozložia; scenáre, rules a quality sa v contracte a mappingu zhodujú; použité ID existujú v špecifikácii.
- UNKNOWN: validácia voči OpenAPI 3.1 schéme (validátor som nespúšťal).

Schéma nevynúti a musí to implementácia: poradie kontrol, jediné prebiehajúce odoslanie na faktúru, atomický zápis stavu, väzbu odoslal, odoslaneKedy a dovodOdmietnutia na stav.

### Approval checklist (AGENTS kap. 9)
| Podmienka | Výsledok |
|---|---|
| Každá operácia má business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | PASS; port mapuje na konzumujúcu službu |
| Názvy podľa glossary | PASS |
| Pozitívne a negatívne scenáre | PASS s medzerami: GET stavu nemá scenár pre 401, 403, 404, 503; POST nemá scenár pre 400 |
| Rules, invariants a lifecycle overiteľné | PASS |
| Authentication, authorization, audit, citlivé údaje | PASS; autentifikácia voči portálu sa neurčuje nad rámec DEC-8 |
| Error behavior a retry/idempotency | PASS; N2..N8 na potvrdenie |
| Project policy | PASS |
| Breaking changes | not applicable (nové contracty) |
| Relevantné DECISION REQUIRED uzavreté | FAIL: U1 |

## Traceability summary
G-EvidenciaFakturSFS → R-PrepojenieSoStatnymPortalomEFaktur → US-024, US-025 → BR-060..065, QR-024, QR-025 → SC-219..231 → operácie (INT-019..021, AS-AutomatickaFakturacia, AC-FakturaciaAUctovnictvo, AC-IntegracnaBrana). traceability.yaml operácie contractu zatiaľ neobsahuje.

## Decision required / ADR
DECISION REQUIRED (pred schválením)

Kontext: R-PrepojenieSoStatnymPortalomEFaktur, 0.11.0, AC-StatnyPortalEFaktur, SBB-16.
Čo specification neurčuje: Enterprise Continuum značí server portálu ako reuse bez ownera, verzie a maturity.
Možnosti: A. Nepreberá sa nič, portál je externý a v testoch náhrada; contract sa nemení. B. Preberá sa; treba dodať zdroj, verziu a ownera a contract podľa nich prehodnotiť.
Odporúčanie AI: A.
Otázka: Potvrdzujete, že sa žiadny building block nepreberá?
Kam zapísať: Requirement.
