> ZAPRACOVANÉ: stories (US-003, US-004), scenáre (SC-018 až SC-030), rules (BR-007 až BR-011), QR-004, LC-DO-StavIzby a traceability sú v spec; DEC-6 až DEC-9 sú v requirements.yaml. Nepoužíva sa ako vstup.

# DRAFT v2 – R-AutomatickaAktualizaciaStavuIzby

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.2.0, architektonický baseline B-01.
Autor: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek. Nahrádza v1 (`DRAFT-R-AutomatickaAktualizaciaStavuIzby.md`), ktorého DEC-1..DEC-5 sú už rozhodnuté (requirements.yaml, ADR-005).

## 1. Pochopenie úlohy
Skontrolovať, čo pre R-AutomatickaAktualizaciaStavuIzby po rozhodnutiach DEC-1..5 stále chýba, a pripraviť iba draft chýbajúcich textových specifications (stories, scenarios, rules/lifecycle, traceability) a otázky.

## 2. Použité vstupy a ich stav
- `spec/manifest.yaml` – spec 0.2.0 (status draft), baseline B-01; views `approved` (Adriana).
- Textové podklady so zápisom `approved`/`reviewed_by: Flóra` (schválenie som neoverovala, preberám zápis): requirements.yaml (vrátane DEC-1..5, F13, F14), actors-processes.yaml, service-realization.yaml, components.yaml, interactions.yaml (INT-003, INT-004), data-objects.yaml, business-rules.yaml (BR-006), quality-requirements.yaml (QR-003), technology-context.yaml, glossary.md, ADR-003, ADR-005 (Accepted), contract-design-profile.yaml, lifecycles.yaml, traceability.yaml, architecture-context.yaml (prečítaných prvých 428 z 605 riadkov).
- **Obrázky otvorené v tomto behu (B-01):** `B-01-service-realization.png` (SR), `B-01-application-usage.png` (AU), `B-01-application-structure.png` (AST), `B-01-business-process-cooperation-02.png` (BPC02).
- **Neotvorené – UNKNOWN:** REQ, MOT, SC, IS, TECH, TU, ACO, BPC01/03/04. Tvrdenia z nich preberám iba z architecture-context.yaml a sú v tomto behu neoverené.
- Nepoužité: `DRAFT-R-EvidenciaServisnychTicketov.md` (zastarané), v1 tohto draftu (nahradený).

## 3. Overené voči obrázkom
| # | Tvrdenie | Obrázok | Výsledok |
|---|---|---|---|
| P1 | Real-time stav izieb → obsluhuje Aktualizáciu stavu izby | SR | PASS |
| P2 | Pracovník údržby je priradený na Vykonanie údržby aj Aktualizáciu stavu izby | SR, BPC02 | PASS |
| P3 | Vykonanie údržby → Aktualizácia stavu izby → Izba pripravená na ubytovanie; Aktualizácia → Stav izby (Access) | BPC02 | PASS |
| P4 | Aktualizácia stavu izby nerealizuje Business Service (zhodné s `business_service: null`) | SR, BPC02 | PASS |
| P5 | Aktuálny stav izieb agreguje Recepciu a rezervácie, Údržbu a servis, Manažment a cenotvorbu; obsahuje Recepčné rozhranie | AST | PASS |
| P6 | Údržba a servis → Stav izby a Údržbová požiadavka (Access) | AST | PASS |
| P7 | Správa pobytu hosťa a Riešenie požiadavky → Aktualizácia stavu izby (smer zhodný s aktuálnym `model_notes`) | AU | PASS |
| P8 | Real-time stav izieb v AU **chýba**; Aktualizáciu obsluhuje Správa rezervácií a check-in; Recepčné rozhranie je pripojené k trom službám, nie k Real-time stav izieb | AU | rozpor je zaznamenaný v DEC-4, nezmenený |

## 4. Chýbajúce informácie a rozpory
| # | Nález | Blokuje |
|---|---|---|
| G1 | `acceptance_scenarios: []` a `BR-006.scenarios: []`; neexistujú stories ani scenarios pre tento Requirement (US-001/002 a SC-001..017 sa týkajú tiketov). | nič – drafty nižšie |
| G2 | Lifecycle DO-StavIzby neexistuje. Sú známe iba hodnoty „Pripravena“, „VUdrzbe“ (ADR-003). Počiatočný stav, povolené prechody a správanie pri opakovanom zázname rovnakej hodnoty nie sú určené. | lifecycle, contract, negatívne scenáre |
| G3 | Význam väzby na BE-IzbaPripravenaNaUbytovanie: BP-AktualizaciaStavuIzby má `outcome: ... nastáva BE-IzbaPripravenaNaUbytovanie`, nie je určené, či platí pri každom zázname alebo iba pri hodnote „Pripravena“, ani či má systémový dôsledok (push sa nepožaduje, QR-003). | scenár so zmienkou udalosti |
| G4 | Identita izby: ADR-003 hovorí o neoverovaní izby iba pri vytvorení ticketu. Pre INT-003/INT-004 nie je určené, čo sa stane pri neznámom čísle izby, ani odkiaľ DO-StavIzby vzniká. | contract, negatívne scenáre |
| G5 | Audit a bezpečnosť: BR-003 (audit) a QR-002 (autentifikácia, role) sú formulované iba pre servisné tickety. Pre zmenu stavu izby chýba audit (kto/kedy) a QR-002 sa explicitne netýka INT-003/INT-004. Profil `contract-design-profile.yaml` (X-Role, 401/403) je všeobecný. | contract |
| G6 | Rozsah čítania: INT-004 „čítanie stavu izby“; nie je určené, či ide o jednu izbu, zoznam izieb alebo oboje (prehľad recepcie z rationale). | contract |
| G7 | Súbeh: dvaja pracovníci zaznamenajú stav tej istej izby súčasne – správanie neurčené (pre tickety je BR-005). | contract, negatívny scenár |
| G8 | Traceability.yaml neobsahuje žiadnu trasu pre tento Requirement. | – |
| G9 | Názov Requirementu „Automatická…“ je po DEC-1 (B) zavádzajúci voči textu; neblokuje, len na vedomie majiteľa. Glossary „Pracovník údržby… aktualizuje stav“ je s DEC-1 konzistentné. | – |
| G10 | Technológia: potvrdené ako ADR-004/ADR-005; deployable Artifact not applicable (zapísal človek). TU/IS/TECH neotvorené – bez vplyvu na tento draft. | – |

## 5. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-AutomatickaAktualizaciaStavuIzby"
  specification_baseline: "0.2.0"
  reason: "Doplniť chýbajúce stories, scenarios, lifecycle a traceability po rozhodnutiach DEC-1..5 pred DESIGN_CONTRACT"
  affected:
    goals: ["G-RealTimePrehladStavuIzieb"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]
    business_processes: ["BP-AktualizaciaStavuIzby"]
    business_services: []          # P4: model nemá BS pre tento proces
    application_services: ["AS-RealTimeStavIzieb"]
    application_components: ["AC-UdrzbaAServis", "ACOL-AktualnyStavIzieb", "AI-RecepcneRozhranie"]
    interfaces_contracts: ["INT-003", "INT-004"]   # approved contract neexistuje
    data_objects: ["DO-StavIzby"]
    technology_elements: []        # not applicable potvrdené v requirements.yaml (F13)
    work_packages_deliverables: []
    decisions: ["ADR-003", "ADR-005"]
    scenarios: []                  # návrhy v časti 6
    tests: []
  open_questions: ["DEC-6", "DEC-7", "DEC-8", "DEC-9"]
```

## 6. Navrhovaný výstup (všetko proposed)

### 6.1 User stories
```
US-DRAFT-003 – Zaznamenanie stavu izby po údržbe
Ako pracovník údržby
chcem po vykonanej údržbe zaznamenať stav izby
aby recepcia vedela, či je izba pripravená na ubytovanie.
Väzby: R-AutomatickaAktualizaciaStavuIzby; ACT-PracovnikUdrzby; BP-AktualizaciaStavuIzby;
AS-RealTimeStavIzieb; INT-003; DO-StavIzby; BR-006; QR-003
```
```
US-DRAFT-004 – Zobrazenie stavu izby
Ako recepčný
chcem vidieť aktuálny stav izby
aby som vedel, či izbu možno ponúknuť na ubytovanie.
Väzby: R-AutomatickaAktualizaciaStavuIzby; ACT-Recepcny; BP-AktualizaciaStavuIzby (výsledok procesu);
AS-RealTimeStavIzieb; INT-004; DO-StavIzby; BR-006; QR-003
Poznámka: pracovník údržby stav izby tiež číta (INT-003, BR-006, DEC-5).
```
Poznámka k väzbe US-DRAFT-004: ACT-Recepcny nie je v modeli priradený k BP-AktualizaciaStavuIzby (BPC02, SR); čítanie recepčným vychádza z DEC-5/INT-004, nie z priradenia v modeli.

### 6.2 Gherkin scenarios (draft; owner Requirementu potvrdzuje význam)
Scenáre používajú iba už rozhodnuté pravidlá (BR-006, QR-003, DEC-1, DEC-5). Tagy `@depends` označujú časti čakajúce na otvorené DEC.

```gherkin
Feature: Stav izby (R-AutomatickaAktualizaciaStavuIzby)

  @SC-DRAFT-R2-01 @BR-006 @INT-003
  Scenario: Pracovník údržby zaznamená izbu ako pripravenú
    Given izba má stav "VUdrzbe"
    When pracovník údržby zaznamená stav izby "Pripravena"
    Then stav izby je "Pripravena"

  @SC-DRAFT-R2-02 @BR-006 @INT-003
  Scenario: Pracovník údržby zaznamená izbu ako v údržbe
    Given izba má stav "Pripravena"
    When pracovník údržby zaznamená stav izby "VUdrzbe"
    Then stav izby je "VUdrzbe"
    # prípustnosť prechodu – DEC-6

  @SC-DRAFT-R2-03 @BR-006 @QR-003 @INT-004
  Scenario: Recepčný vidí zaznamenaný stav izby pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe stav "Pripravena"
    When recepčný zobrazí stav tejto izby
    Then recepčný vidí stav "Pripravena"

  @SC-DRAFT-R2-04 @BR-006 @QR-003 @INT-003
  Scenario: Pracovník údržby vidí zaznamenaný stav izby pri najbližšom čítaní
    Given pracovník údržby zaznamenal izbe stav "VUdrzbe"
    When pracovník údržby zobrazí stav tejto izby
    Then pracovník údržby vidí stav "VUdrzbe"

  @SC-DRAFT-R2-05 @BR-006 @INT-004 @depends:DEC-8
  Scenario: Recepčný nemôže zmeniť stav izby
    Given izba má stav "VUdrzbe"
    When recepčný sa pokúsi zaznamenať stav izby "Pripravena"
    Then zmena sa nevykoná
    And stav izby zostane "VUdrzbe"
    And recepčný je informovaný o chýbajúcom oprávnení

  @SC-DRAFT-R2-06 @QR-003 @depends:DEC-8
  Scenario: Nedostupná služba stavu izieb pri zázname stavu
    Given služba stavu izieb je dočasne nedostupná
    When pracovník údržby zaznamená stav izby "Pripravena"
    Then pracovník údržby vidí chybovú hlášku
    And môže akciu zopakovať ručne

  @SC-DRAFT-R2-07 @DEC-1 @R-EvidenciaServisnychTicketov
  Scenario: Uzavretie servisného ticketu nezmení stav izby
    Given izba má stav "VUdrzbe"
    And servisný ticket tejto izby je vo stave "Vykonavana"
    When pracovník údržby uzavrie servisný ticket
    Then ticket je vo stave "Vyriesena"
    And stav izby zostane "VUdrzbe"
```
Neprípravujem scenáre pre neznámu izbu, neplatnú hodnotu stavu, súbeh a audit – správanie nie je určené (G2, G4, G5, G7).

### 6.3 Návrh rules / lifecycle (proposed; iba z rozhodnutých vstupov)
```yaml
# proposed – na zapracovanie človekom
business_rules_proposed:
  - id: "BR-DRAFT-007"
    title: "Zmena stavu servisného ticketu nemení stav izby"
    type: "invariant"
    statement: >
      Zmena stavu servisného ticketu stav izby (DO-StavIzby) nemení; stav izby sa mení
      iba zaznamenaním stavu pracovníkom údržby cez INT-003.
    source: "requirements.yaml DEC-1 (B); ADR-005 Consequences"
    requirements: ["R-AutomatickaAktualizaciaStavuIzby"]
    scenarios: ["SC-DRAFT-R2-07"]
  - id: "BR-DRAFT-008"
    title: "Stav izby má iba povolené hodnoty"
    type: "invariant"
    statement: 'DO-StavIzby.stav je „Pripravena“ alebo „VUdrzbe“.'
    source: "ADR-003; data-objects.yaml"
    requirements: ["R-AutomatickaAktualizaciaStavuIzby"]
    scenarios: []     # negatívny scenár čaká na DEC-6 (reakcia na neplatnú hodnotu)

lifecycle_proposed:
  id: "LC-DO-StavIzby"
  data_object: "DO-StavIzby"
  states: ["Pripravena", "VUdrzbe"]
  initial_state: null      # OTVORENÉ – DEC-6
  transitions: []          # OTVORENÉ – DEC-6 (nie je určené, ktoré prechody a guardy)
```
BR-006 ostáva nezmenené; návrh priradenia scenárov: SC-DRAFT-R2-01..05 → BR-006 (SC-05 negatívny), SC-DRAFT-R2-03/04/06 → QR-003.

### 6.4 Návrh traceability (proposed riadky)
- G-RealTimePrehladStavuIzieb → R-AutomatickaAktualizaciaStavuIzby (MOT, neoverené v tomto behu; z architecture-context).
- R-AutomatickaAktualizaciaStavuIzby → BP-AktualizaciaStavuIzby → AS-RealTimeStavIzieb (SR P1).
- AS-RealTimeStavIzieb → AC-UdrzbaAServis (components.yaml, ADR-005); → ACOL-AktualnyStavIzieb (SC, neoverené).
- INT-003, INT-004 → AS-RealTimeStavIzieb; INT-003/INT-004 → ADR-005, ADR-003; AC-UdrzbaAServis → DO-StavIzby (existuje).
- R-AutomatickaAktualizaciaStavuIzby → BR-006, BR-DRAFT-007, BR-DRAFT-008, QR-003, ADR-005, ADR-004 (F13), US-DRAFT-003/004, SC-DRAFT-R2-01..07, INT-003, INT-004, DO-StavIzby.
- BR-006 → SC-DRAFT-R2-01..05; QR-003 → SC-DRAFT-R2-03, -04, -06; BR-DRAFT-007 → SC-DRAFT-R2-07.

### 6.5 Glossary (návrh)
Bez nového pojmu – „Stav izby v reálnom čase“ je v glossary po DEC-3 definovaný. Voliteľná poznámka k G9 patrí človeku.

## 7. Validation results
- PASS: ID R-AutomatickaAktualizaciaStavuIzby, AS-RealTimeStavIzieb, ACOL-AktualnyStavIzieb, AC-UdrzbaAServis, INT-003, INT-004, DO-StavIzby, BP-AktualizaciaStavuIzby, BO-StavIzby, BR-006, QR-003, ADR-003, ADR-005 existujú a sú vzájomne konzistentné; P1–P7 voči obrázkom.
- PASS: actors-processes `model_notes` (smer Triggering) zodpovedá AU (v1 F11 je opravené).
- Zaznamenané, nie opravené: P8 (AU nezobrazuje AS-RealTimeStavIzieb; rozhodnuté v DEC-4).
- UNKNOWN: REQ, MOT, SC, IS, TECH, TU, ACO, BPC01/03/04 neotvorené.
- Otvorené: G2–G7.
- Not applicable (už potvrdené v requirements.yaml): deployable Artifact; reuse catalog / GAP Analysis – človek potvrdí.

## 8. Traceability summary
R-AutomatickaAktualizaciaStavuIzby ← AS-RealTimeStavIzieb (REQ, neoverené v tomto behu) → Serving → BP-AktualizaciaStavuIzby ← ACT-PracovnikUdrzby. AS-RealTimeStavIzieb ← AC-UdrzbaAServis (ADR-005) → DO-StavIzby. INT-003/INT-004 → AS-RealTimeStavIzieb. Vetva Requirement → Rule → Scenario existuje iba ako návrh v 6.3/6.4; test neexistuje.

## 9. DECISION REQUIRED

### DEC-6 – Lifecycle DO-StavIzby, neznáma izba, neplatná hodnota (G2, G4)
**Kontext:** R-AutomatickaAktualizaciaStavuIzby, baseline 0.2.0, DO-StavIzby, INT-003, ADR-003.
**Čo specification neurčuje:** počiatočný stav izby, povolené prechody medzi „Pripravena“ a „VUdrzbe“ a reakciu na neznáme číslo izby alebo neplatnú hodnotu.
**Možnosti:**
A. Pracovník údržby môže zaznamenať ktorúkoľvek z dvoch hodnôt kedykoľvek (aj rovnakú znova); neplatná hodnota a neznáma izba sa zamietnu s chybou. Dôsledok: jednoduchý lifecycle bez guardov.
B. Prechody sú obmedzené (napr. „Pripravena“ iba z „VUdrzbe“) a je určený počiatočný stav. Dôsledok: treba definovať zamietnutie neplatného prechodu.
**Odporúčanie AI:** žiadne – ide o business význam.
**Otázka pre človeka:** Ktoré zmeny stavu izby sú povolené, aký je počiatočný stav izby a čo sa stane pri neznámej izbe a neplatnej hodnote?
**Kam zapísať:** Rule + lifecycles.yaml (LC-DO-StavIzby).

### DEC-7 – Audit zmeny stavu izby (G5)
**Kontext:** DO-StavIzby, BR-003 (iba tickety), INT-003.
**Čo specification neurčuje:** či sa zmena stavu izby eviduje (kto, kedy, predchádzajúci stav).
**Možnosti:**
A. Bez auditu a histórie (ako ADR-003 „bez retencie auditu“); DO-StavIzby drží iba aktuálnu hodnotu.
B. Zaznamenať rolu a čas poslednej zmeny (a prípadne históriu); DO-StavIzby sa rozšíri o polia.
**Otázka pre človeka:** Má sa zmena stavu izby auditovať a ak áno, čo sa eviduje?
**Kam zapísať:** Rule / data-objects.yaml.

### DEC-8 – Oprávnenia a chybové správanie pre INT-003/INT-004 (G5)
**Kontext:** BR-006, QR-002, QR-003, contract-design-profile.yaml, SC-DRAFT-R2-05/06.
**Čo specification neurčuje:** či QR-002 (prihlásenie, X-Role, 401/403, informovanie actora) a QR-001 (problem-details, bez retry) platia aj pre stav izby.
**Možnosti:**
A. Rovnaká politika ako pre tickety (profil: X-Role; chýbajúca rola 401, rola bez oprávnenia 403; zamietnutie actor vidí). Dôsledok: rozšíriť rozsah QR-002 na INT-003/INT-004.
B. Samostatné pravidlá pre stav izby.
**Odporúčanie AI:** A je v súlade s approved profilom (technická voľba na potvrdenie).
**Otázka pre človeka:** Rozširuje sa QR-002 aj na INT-003 a INT-004?
**Kam zapísať:** Quality requirement (QR-002 alebo nový QR) / Project policy.

### DEC-9 – Rozsah čítania a súbeh zápisov (G3, G6, G7)
**Kontext:** INT-003, INT-004, BE-IzbaPripravenaNaUbytovanie.
**Čo specification neurčuje:** či sa číta jedna izba alebo zoznam izieb, ako sa rieši súbežný zápis tej istej izby (posledný zápis vyhráva?) a čo znamená BE-IzbaPripravenaNaUbytovanie pre systém.
**Možnosti:**
A. Čítanie jednej izby aj zoznamu všetkých izieb; posledný zápis vyhráva; udalosť je iba business výsledok bez systémového dôsledku.
B. Iba čítanie jednej izby; súbeh sa rieši (špecifikovať spôsob); udalosť sa v systéme eviduje.
**Otázka pre človeka:** Aké čítanie stavu izby je v rozsahu, ako sa správa súbežný zápis a má udalosť „Izba pripravená na ubytovanie“ systémový dôsledok?
**Kam zapísať:** Requirement / Rule / interactions.yaml.

## 10. ADR
ADR-005 je Accepted, nemením. Po DEC-6..DEC-9 nie je potrebný nový ADR, ak vyjdu varianty A (bez novej technológie a hranice); inak draft. Návrh zmeny manifestu: žiadny (drafty sú v `spec/drafts/` ako working).
