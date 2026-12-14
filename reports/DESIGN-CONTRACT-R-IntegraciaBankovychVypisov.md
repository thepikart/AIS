# DESIGN_CONTRACT report – R-IntegraciaBankovychVypisov

Stav: report návrhu. **Aktualizácia 2026-12-14:** contract 0.1.0 vrátane N1..N9 schválil človek a je v `spec/contracts/approved/` (parovanie-platieb.approval.yaml). Text nižšie opisuje stav pri návrhu.

## Pochopenie úlohy
Navrhnúť contract pre INT-014 a INT-015 podľa approved architecture a contract-design-profile.yaml a namapovať každú operáciu.

## Režim a specification baseline
DESIGN_CONTRACT, spec 0.9.0, B-02 (views s prefixom B-01 sú v manifeste registrované ako approved).

## Použité autoritatívne vstupy
requirements.yaml (DEC-1..23), actors-processes, service-realization, components, data-objects, interactions (INT-014, INT-015), lifecycles, business-rules (BR-045..053), quality-requirements (QR-018..020), glossary, US-018..020 a features, contract-design-profile.yaml, ADR-004, ADR-008 (Accepted), approved contracts (vzor).

| Obrázok (manifest: approved, Adriana) | Použitá väzba |
|---|---|
| B-01-requirements-realization | Párovanie platieb realizuje Requirement |
| B-02-service-realization | Párovanie platieb obsluhuje Vyúčtovanie a fakturáciu |
| B-02-application-usage | tá istá obsluha; služba je spojená s Rozhraním terminálu; proces číta a zapisuje Faktúru |
| B-02-business-process-cooperation-01 | proces číta a zapisuje Faktúru, realizuje Fakturáciu a zúčtovanie |
| B-01-application-structure | Fakturácia a účtovníctvo pristupuje k Účtovnému dokladu |
| B-01-technology | Bankový systém je spojený s Internetom |

## Chýbajúce informácie alebo rozpory
Blokujúca integračná ani business otázka nevznikla.

Väzby, ktoré sa z otvorených obrázkov **nedajú overiť** a neodhadujú sa:
- AI-RecepcneRozhranie pre túto službu (AU ukazuje Rozhranie terminálu); contract sa opiera o DEC-6,
- služba, protokol a smer závislosti bankového systému; contract sa opiera o ADR-008 a DEC-2,
- priradenie AS-ParovaniePlatieb ku komponentu (Solution Concept sa neotváral; prevzaté z architecture-context a DEC-1),
- DO-BankovaTransakcia v modeli nie je.

Ďalšie:
- Model má ADR-05 v stave Navrhnuté; bankovú časť rozhoduje ADR-008.
- Úložisko je in-memory (ADR-004): po reštarte sa stratia transakcie aj faktúry a číselný rad začne od 0001, takže staré platby by sa po opätovnom načítaní mohli spárovať s novými faktúrami s rovnakým číslom. Pre candidate code prijateľné, pre prevádzku nie.

## Impact analysis
```yaml
change:
  mode: "DESIGN_CONTRACT"
  requirement: "R-IntegraciaBankovychVypisov"
  specification_baseline: "0.9.0"
  reason: "Navrhnúť contract INT-014 a INT-015"
  affected:
    goals: ["G-AutomatickeParovaniePlatieb"]
    actors_roles: ["ROLE-UctovnikFinancnyPracovnik"]
    business_processes: ["BP-VyuctovanieAFakturacia"]
    business_services: ["BS-FakturaciaAZuctovanie"]
    application_services: ["AS-ParovaniePlatieb"]
    application_components: ["AC-FakturaciaAUctovnictvo", "AC-HotelovaAplikacia"]
    interfaces_contracts: ["parovanie-platieb 0.1.0 (proposed)", "bankovy-system 0.1.0 (proposed)", "AI-RecepcneRozhranie", "INT-014", "INT-015"]
    data_objects: ["DO-BankovaTransakcia", "DO-UctovnyDoklad"]
    technology_elements: ["NODE-BankovySystem"]
    work_packages_deliverables: []
    decisions: ["ADR-004", "ADR-008"]
    scenarios: ["SC-158..SC-179"]
    tests: []
  open_questions: ["N1..N9 (potvrdenie volieb návrhu)"]
```

## Navrhovaný výstup
- [parovanie-platieb.openapi.yaml](../spec/contracts/approved/parovanie-platieb.openapi.yaml): päť operácií.
- [bankovy-system.interface.yaml](../spec/contracts/approved/bankovy-system.interface.yaml): port na bankový systém.
- [parovanie-platieb.mapping.yaml](../spec/contracts/approved/parovanie-platieb.mapping.yaml): mapovanie a voľby N1..N9.

Event sa nenavrhuje (DEC-6). Approved contract fakturacia sa nemení. Nové ADR nevzniká.

## Validation results
- PASS: YAML sa dá načítať; všetky lokálne $ref sa rozložia; päť operationId.
- PASS: rules, quality, Data Objects, interakcie, scenáre a cesty sa v contracte a mappingu zhodujú.
- PASS: SC-158..179, BR-045..053 a QR-018..020 sú priradené; použité ID existujú v špecifikácii.
- UNKNOWN: validácia voči OpenAPI 3.1 schéme (validátor nie je nainštalovaný).

Schéma nevynúti a musí to implementácia: rozsah a platnosť transakcie, jedinečnosť identifikátora, jednu transakciu na faktúru aj pri súbehu, atomické uloženie, poradie kontrol, väzbu cisloFaktury a sposobParovania na stav.

### Approval checklist (AGENTS kap. 9)
| Podmienka | Výsledok |
|---|---|
| Každá operácia má business dôvod a Requirement ID | PASS |
| Mapovanie na Application Service a Component | PASS; port mapuje na konzumujúcu službu, poskytovateľ je externý uzol bez služby v špecifikácii |
| Názvy podľa glossary | PASS |
| Pozitívne a negatívne scenáre s pozorovateľným výsledkom | PASS s medzerami: 401 má scenár iba pri zozname (SC-175); 404 pri detaile a zrušení, 400 a 503 mimo načítania nemajú vlastný scenár |
| Rules, invariants a lifecycle overiteľné | PASS |
| Authentication, authorization, audit, citlivé údaje | PASS; autentifikácia voči banke sa neurčuje (ADR-008) |
| Error behavior a retry/idempotency | PASS; N3, N4, N5, N9 na potvrdenie |
| Project policy | PASS |
| Breaking changes | not applicable (nové contracty) |
| Relevantné DECISION REQUIRED uzavreté | PASS |

## Traceability summary
G-AutomatickeParovaniePlatieb → R-IntegraciaBankovychVypisov → US-018..020 → BR-045..053, QR-018..020 → SC-158..179 → operácie (INT-014, INT-015, AS-ParovaniePlatieb, AC-FakturaciaAUctovnictvo, DO-BankovaTransakcia). Testy a code neexistujú. traceability.yaml operácie contractu neobsahuje (v tomto režime sa nemení).

## Decision required / ADR
Žiadne DECISION REQUIRED. Na ľudské potvrdenie: N1..N9 a schválenie verzie 0.1.0. ADR nevzniká.
