# DRAFT v2 – R-RealTimeAktualizaciaUloh

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.3.0 (manifest `status: draft`), architektonický baseline B-01.
Autor: AI. Zapracovanie do autoritatívnych súborov vykoná človek. Nahrádza v1 (`DRAFT-R-RealTimeAktualizaciaUloh.md`), ktorého DEC-1, DEC-2 a DEC-3 sú už rozhodnuté (requirements.yaml: všetky variant A).

## 1. Pochopenie úlohy
Skontrolovať, čo pre R-RealTimeAktualizaciaUloh stále chýba po zapracovaní DEC-1..3 (Requirement, QR-005, US-005, US-006, SC-033, SC-034, glossary, interactions, traceability), a pripraviť iba draft chýbajúcich textových doplnení a otázky.

## 2. Použité vstupy a ich stav
- `spec/manifest.yaml` – spec 0.3.0, `status: draft`, baseline B-01; views `approved` (Adriana).
- Textové podklady so zápisom `approved` / `reviewed_by: Flóra` (schválenie som neoverovala): requirements.yaml (vrátane DEC-1..3 a scope_notes), quality-requirements.yaml (QR-001, QR-002, QR-005), business-rules.yaml (BR-001..005), actors-processes.yaml, service-realization.yaml, components.yaml, interactions.yaml, data-objects.yaml, lifecycles.yaml, glossary.md, technology-context.yaml, traceability.yaml, stories US-005/US-006 a ich features, approved contract `servisne-tickety` 0.1.1 (mapping a approval), ADR-002..004.
- **Obrázky otvorené v tejto session (B-01):** MOT, REQ, SR, AU, AST, ACO, BPC02. **Neotvorené – UNKNOWN:** ORG, SC, BPC01/03/04, IS, TU, TECH.
- Pracovné návrhy a neoverené údaje (v1 draft, architecture-context.yaml ako ručný súhrn) nepovažujem za schválené.

## 3. Overené voči obrázkom (bez zmeny oproti v1)
| # | Tvrdenie | Obrázok | Výsledok |
|---|---|---|---|
| P1 | R-RealTimeAktualizaciaUloh realizuje Principle „Automatizované procesy a úlohy“, ktoré ovplyvňuje 4 Goals (`source_goals`) | MOT | PASS |
| P2 | AS „Správa úloh a požiadaviek údržby“ realizuje R-RealTimeAktualizaciaUloh; **AS „Servisné tickety“ ho v REQ nerealizuje** (realizuje iba R-EvidenciaServisnychTicketov) | REQ | PASS; nález N1 |
| P3 | Správa úloh a požiadaviek údržby obsluhuje Vykonanie údržby a je pripojená k Recepčnému rozhraniu | AU, SR | PASS |
| P4 | Recepčný je priradený k Zaevidovaniu požiadavky, nie k Vykonaniu údržby | BPC02 | PASS (poznámka už je v US-005) |

## 4. Kontrola povinného kontextu po DEC-1..3
| Položka | Stav |
|---|---|
| Goal, Requirement | doplnené: text Requirementu určuje „úlohu údržby“ = servisný ticket a „real-time“ = viditeľnosť pri najbližšom čítaní |
| Actors, process, service | ACT-PracovnikUdrzby (owner), ACT-Recepcny (čítanie, BR-001); BP-VykonanieUdrzby (`requirements` doplnené), BS-ServisAUdrzbaIzieb (SR) |
| Application Usage, Service Realization, Structure | AS-SpravaUlohAPoziadaviekUdrzby poskytuje AC-UdrzbaAServis; `allowed_dependencies: []` bez zmeny |
| Integrácia | INT-001 aj INT-002 majú Requirement doplnený; synchronous REST (ADR-002/003); bez brokera |
| Data Objects, lifecycle | DO-UdrzbovaPoziadavka, LC-DO-UdrzbovaPoziadavka; nový Data Object nevzniká |
| Rules | BR-001..005 platia, nové pravidlo sa nepridáva (scope_notes) |
| Quality, security | QR-005 (viditeľnosť), QR-001 (nedostupnosť), QR-002 (autentifikácia, role) |
| Scenarios | SC-033, SC-034 (features US-005, US-006) |
| ADR | nový ADR nevzniká (DEC-2) |
| Technology / deployment | not applicable zapísané v technology-context.yaml a scope_notes (technológia ako ADR-004) |
| Traceability | Goals → Requirement, Requirement → AS, BP, INT-001/002, DO, QR-005, SC-033/034, US-005/006, QR-005 → SC doplnené |
| Contract | approved `servisne-tickety` 0.1.1 sa nemení (DEC-2); jeho mapping a `approval.yaml` (`specification_version: 0.1.0`) SC-033/034 nespomínajú |

## 5. Nálezy a otvorené otázky
| # | Nález | Blokuje |
|---|---|---|
| N1 | US-005 používa AS-ServisneTickety a INT-001, ale `realized_by` Requirementu je iba AS-SpravaUlohAPoziadaviekUdrzby a REQ view väzbu AS-ServisneTickety → Requirement nezobrazuje. Approved contract operáciu `zobrazitServisnyTicket` mapuje na obe AS a obe INT, takže správanie je zdokumentované. | nič, rozhodnutie o zápise (DEC-4) |
| N2 | SC-033 a SC-034 nie sú v approved mappingu ani v `x-scenarios` approved contractu `servisne-tickety`. AI approved contract ani mapping nemení; zápis pokrytia tým scenárom je ľudské rozhodnutie. | DESIGN/IMPLEMENT závislé od pokrytia (DEC-5) |
| N3 | SC-033 má v `When` dve akcie (prevzatie ticketu a zobrazenie), čo je proti Gherkin pravidlu „When opisuje jednu podstatnú akciu“. Návrh prepisu v 6.1. | nič |
| N4 | Features SC-033/034 majú tagy @BR-001, @BR-002, ale `scenarios` v BR-001 (SC-001, 005, 007) a BR-002 (SC-003, 004, 006, 009, 013, 014, 015) ich neuvádzajú; v traceability.yaml nie je riadok BR-001/BR-002 → SC-033/034. | nič, na vedomie vlastníka pravidiel |
| N5 | QR-005 hovorí o zmene viditeľnej „pracovníkom údržby“ aj „recepčným“, ale pre zmenu stavu pozná scenáre iba recepčného (SC-033); zaevidovanie sa overuje iba pre pracovníka (SC-034). Chýba čítanie zmeny stavu pracovníkom údržby (identita je podľa roly, ADR-003, preto nejde rozlíšiť „iný pracovník“). | nič |
| N6 | traceability.yaml nemá riadky Requirement → BR-001, BR-002, ADR-002, ADR-003, ADR-004 (R-EvidenciaServisnychTicketov ich má). | nič |
| N7 | Pre IMPLEMENT: SC-033/034 nemajú acceptance testy (existujúce testy končia pri SC-032). | nič, je to práca IMPLEMENT_CHANGE |
| N8 | Princíp (MOT) – otázka „potvrdiť zámer“ z architecture-context.yaml pri Requirement → Principle zostáva otvorená pre majiteľa. | nič |

## 6. Navrhovaný výstup (proposed)

### 6.1 Návrh prepisu scenára SC-033 (na rozhodnutie vlastníka Requirementu)
```gherkin
  @SC-DRAFT-R3-01 @R-RealTimeAktualizaciaUloh @BR-001 @QR-005
  Scenario: Recepčný vidí zmenu stavu ticketu pri najbližšom zobrazení
    Given pracovník údržby prevzal servisný ticket
    When recepčný si zobrazí servisný ticket
    Then recepčný vidí stav "Prijata"

  @SC-DRAFT-R3-02 @R-RealTimeAktualizaciaUloh @BR-002 @QR-005
  Scenario: Pracovník údržby vidí zmenu stavu ticketu pri najbližšom zobrazení
    Given pracovník údržby prevzal servisný ticket
    When pracovník údržby si zobrazí servisný ticket
    Then pracovník údržby vidí stav "Prijata"
```
Prvý scenár by nahradil SC-033 (rovnaký význam), druhý by doplnil N5. Číslovanie a prijatie určuje človek.

### 6.2 Návrh traceability (proposed riadky)
R-RealTimeAktualizaciaUloh → BR-001, BR-002 („Requirement je spresnený business rule“); → ADR-002, ADR-003, ADR-004 (podľa vzoru R-EvidenciaServisnychTicketov); BR-001 → SC-033, BR-002 → SC-034 (alebo odstrániť tagy BR z features, N4); `servisne-tickety` → SC-033/SC-034 až po rozhodnutí DEC-5.

### 6.3 Návrh pre contract (bez zmeny approved súborov)
Operácie `zobrazitServisnyTicket` (SC-033, recepčný aj pracovník údržby) a `zobrazitServisneTickety` (SC-034) už vracajú aktuálny stav a zoznam ticketov; nový contract, operation ani event sa nenavrhuje. Zápis do approved mappingu (`scenario_coverage`) vykoná iba človek.

### 6.4 Nenavrhované
Nové business rules, lifecycle, Data Objects, ADR, QR – spec ich nepodporuje (scope_notes).

## 7. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-RealTimeAktualizaciaUloh"
  specification_baseline: "0.3.0"
  reason: "Skontrolovať konzistenciu po DEC-1..3 a pripraviť drafty a otázky pred prípadným IMPLEMENT_CHANGE"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]
    business_processes: ["BP-VykonanieUdrzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-SpravaUlohAPoziadaviekUdrzby", "AS-ServisneTickety (N1)"]
    application_components: ["AC-UdrzbaAServis"]
    interfaces_contracts: ["INT-001", "INT-002", "servisne-tickety 0.1.1 (approved, bez zmeny)"]
    data_objects: ["DO-UdrzbovaPoziadavka"]
    technology_elements: []   # not applicable, zapísané
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: ["SC-033", "SC-034"]
    tests: []
  open_questions: ["DEC-4", "DEC-5"]
```

## 8. Validation results
- PASS: ID R-RealTimeAktualizaciaUloh, QR-005, SC-033, SC-034, US-005, US-006, INT-001, INT-002, AS-SpravaUlohAPoziadaviekUdrzby, AS-ServisneTickety, BP-VykonanieUdrzby, BS-ServisAUdrzbaIzieb, DO-UdrzbovaPoziadavka existujú; QR-005 ↔ SC-033/034 ↔ features sú zhodné; glossary rozpor „úloha“ je odstránený; P1, P3, P4 voči obrázkom.
- Zaznamenané: N1..N8.
- UNKNOWN: ORG, SC, BPC01/03/04, IS, TU, TECH neotvorené.
- Not applicable (zapísané človekom): technológia, deployable Artifact, nový ADR; reuse catalog a GAP Analysis – potvrdí človek.

## 9. Traceability summary
Goals ← (cez PRC) R-RealTimeAktualizaciaUloh → AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis; → BP-VykonanieUdrzby; → INT-001, INT-002 → servisne-tickety (approved); → DO-UdrzbovaPoziadavka; → QR-005 → SC-033, SC-034; US-005/006 → Requirement. Vetva po test chýba (IMPLEMENT_CHANGE); BR-001/002 → SC-033/034 a pokrytie SC-033/034 v approved mappingu chýbajú (N2, N4).

## 10. DECISION REQUIRED

**Blokujúce rozhodnutie pre návrh contractu nie je**: DEC-1..3 sú rozhodnuté a approved contract sa nemení. Dve otázky sa týkajú zápisu do autoritatívnych vstupov.

DECISION REQUIRED

**DEC-4 – Application Service pre čítanie recepčným (N1)**
Kontext: R-RealTimeAktualizaciaUloh, baseline 0.3.0; US-005 (AS-ServisneTickety, INT-001), requirements.yaml `realized_by`, REQ view.
Čo specification neurčuje: či AS-ServisneTickety patrí medzi realizátorov Requirementu, ak ho REQ view nezobrazuje.
Možnosti:
A. Doplniť AS-ServisneTickety do `realized_by` (a prípadne do modelu); zodpovedá US-005 a INT-001. Dôsledok: zmena Requirementu a modelu (mimo AI).
B. Ponechať iba AS-SpravaUlohAPoziadaviekUdrzby; US-005 a INT-001 sa upravia na túto AS. Dôsledok: zmena story a interakcie.
Odporúčanie AI: žiadne.
Otázka pre človeka: Je AS-ServisneTickety realizátorom R-RealTimeAktualizaciaUloh?
Kam zapísať rozhodnutie: Requirement (`realized_by`) / model.

DECISION REQUIRED

**DEC-5 – Pokrytie SC-033/034 v approved contracte (N2)**
Kontext: `servisne-tickety` 0.1.1 (approved, `specification_version: 0.1.0`), DEC-2, mapping `scenario_coverage`.
Čo specification neurčuje: či sa SC-033/034 zapíšu do approved mappingu a `x-scenarios` (zmena approved súboru).
Možnosti:
A. Zapísať pokrytie (nová verzia approved mappingu alebo contractu 0.1.2) s novým schválením. Dôsledok: contract tests môžu pokryť SC-033/034 priamo.
B. Approved contract nechať; SC-033/034 overia iba acceptance testy a traceability. Dôsledok: mapping neobsahuje SC-033/034.
Odporúčanie AI: žiadne.
Otázka pre človeka: Zapísať pokrytie SC-033/034 do approved contractu, alebo ho nechať bez zmeny?
Kam zapísať rozhodnutie: Contract.

Po položení otázok nevytváram contract ani code závislý od odpovedí.

## 11. ADR
Žiadny nový ADR sa nepripravuje; ADR-002/003/004 nemením. Návrh zmeny manifestu: žiadny (draft je v `spec/drafts/` ako working).
