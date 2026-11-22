> ZASTARANÉ: nahradené DRAFT v2; DEC-1 až DEC-5 sú zapísané v requirements.yaml a ADR-005. Nepoužíva sa ako vstup.

# DRAFT v1 – R-AutomatickaAktualizaciaStavuIzby

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.2.0, architektonický baseline B-01.
Autor draftu: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek.

## 1. Použité vstupy a ich stav

- `spec/manifest.yaml` (spec 0.2.0, status draft, baseline B-01; všetky views `approved`, reviewed_by Adriana).
- Textové podklady (záznamy majú `status: approved`, `reviewed_by: Flóra`; schválenie som neverifikovala, preberám ho tak, ako je zapísané): requirements.yaml, actors-processes.yaml, service-realization.yaml, components.yaml (ACOL-AktualnyStavIzieb), interactions.yaml (INT-003), data-objects.yaml, technology-context.yaml, glossary.md, ADR-003 (Accepted), quality-requirements.yaml, business-rules.yaml, lifecycles.yaml, traceability.yaml, architecture-context.yaml.
- **Obrázky otvorené v tomto behu (B-01):** Service Realization (SR), Requirements Realization (REQ), Application Usage (AU), Application Structure (AST), BPC02 Servis a údržba izby.
- **Neotvorené v tomto behu – UNKNOWN:** MOT, ORG, SC, IS, TECH, TU, ACO, BPC01/03/04. Tvrdenia z nich preberám iba z architecture-context.yaml a označujem ich ako neoverené v tomto behu.
- `DRAFT-R-EvidenciaServisnychTicketov.md` je označený ako ZASTARANÉ – nepoužité.

## 2. Overené voči obrázkom (PASS)

| # | Tvrdenie | Obrázok |
|---|---|---|
| P1 | AS-RealTimeStavIzieb → Realization → R-AutomatickaAktualizaciaStavuIzby | REQ |
| P2 | AS-RealTimeStavIzieb → Serving → BP-AktualizaciaStavuIzby | SR |
| P3 | ACT-PracovnikUdrzby assigned na BP-AktualizaciaStavuIzby (aj BP-VykonanieUdrzby) | BPC02, SR |
| P4 | BP-VykonanieUdrzby → Triggering → BP-AktualizaciaStavuIzby → Triggering → BE-IzbaPripravenaNaUbytovanie | BPC02, SR |
| P5 | BP-AktualizaciaStavuIzby → Access → BO-StavIzby | BPC02 |
| P6 | BP-AktualizaciaStavuIzby nerealizuje žiadnu Business Service (zhodné s `business_service: null`) | SR, BPC02 |
| P7 | ACOL-AktualnyStavIzieb agreguje AC-RecepciaARezervacie, AC-UdrzbaAServis, AC-ManazmentACenotvorba; obsahuje (Composition) AI-RecepcneRozhranie | AST |
| P8 | AC-UdrzbaAServis → Access → DO-StavIzby a DO-UdrzbovaPoziadavka | AST |
| P9 | AS-SpravaRezervaciiACheckIn → Serving → BP-AktualizaciaStavuIzby | AU |

## 3. Chýbajúce informácie a rozpory

| # | Nález | Dôkaz | Výsledok | Blokuje |
|---|---|---|---|---|
| F1 | **Requirement hovorí „automaticky“, proces je manuálny.** `statement`: „Systém musí automaticky aktualizovať stav izby“. BP-AktualizaciaStavuIzby `main_flow`: „Pracovník údržby aktualizuje stav izby podľa vykonanej údržby“. Glossary: pracovník údržby „po jej dokončení aktualizuje stav izby“. Spúšťač (čo je „vykonaná údržba“?) nie je určený. | requirements.yaml; actors-processes.yaml; glossary.md | FAIL (rozpor) | pravidlá, lifecycle, scenáre, contract |
| F2 | **AS-RealTimeStavIzieb sa v Application Usage view nezobrazuje.** V AU obsluhuje BP-AktualizaciaStavuIzby iba AS-SpravaRezervaciiACheckIn; AS-RealTimeStavIzieb tam nie je, ani jeho väzba na rozhranie. Väzba Serving je len v SR. | AU vs. SR | FAIL / chýba AU väzba | INT-003, contract |
| F3 | **Dvaja poskytovatelia služby pre jeden proces.** BP-AktualizaciaStavuIzby obsluhujú AS-RealTimeStavIzieb (SR) aj AS-SpravaRezervaciiACheckIn (AU). Nie je určené, ktorá z nich je zodpovedná za zmenu stavu izby. | AU, SR | UNKNOWN | rozhodnutie o zodpovednosti |
| F4 | **Zodpovedný komponent.** AS-RealTimeStavIzieb realizuje Application Collaboration ACOL-AktualnyStavIzieb (podľa architecture-context; SC view neotvorený), ktorá má `responsibility: null`. DO-StavIzby vlastní AC-UdrzbaAServis (ADR-003, AST Access), no AC-RecepciaARezervacie (check-in/out mení stav izby podľa BPC01 – neotvorené) a AC-ManazmentACenotvorba sú v tej istej kolaborácii. Práva zápisu a allowed_dependencies nie sú určené (`allowed_dependencies: []`). | components.yaml; ADR-003; AST | UNKNOWN | rozhodnutie |
| F5 | **INT-003 `communication_style: undecided`, `decision: null`.** Nie je rozhodnuté API vs event ani „real-time“ mechanizmus; chýba ADR ekvivalentný ADR-002 pre INT-003. | interactions.yaml | otvorené | contract, ADR |
| F6 | **„Real-time“ nie je definovaný.** Žiadna QR (latencia, spôsob doručenia recepcii). ADR-003 výslovne neurčuje SLA pre ticketové rozhrania; pre stav izby nie je nič. | quality-requirements.yaml | otvorené | QR |
| F7 | **Konzument stavu.** Rationale: prehľad recepcie. INT-003 má konzumenta iba ACT-PracovnikUdrzby (aktualizuje). Čítanie stavu recepčným nie je v žiadnej interakcii ani pravidle (BR-001 sa týka iba ticketov). | requirements.yaml; interactions.yaml | otvorené | rules, contract |
| F8 | **Hranica rozsahu.** AS-RealTimeStavIzieb realizuje aj R-InteraktivnyKalendarObsadenosti (REQ) a G-PrehladBlokovanychAObsadenychIzieb (SC, neotvorené). Glossary: stav izby nie je obsadenosť. Nie je určené, čo patrí do tohto Requirementu. | REQ; glossary.md | informatívne | – |
| F9 | **Lifecycle DO-StavIzby neexistuje.** Hodnoty „Pripravena“, „VUdrzbe“ sú v ADR-003, prechody a väzba na lifecycle ticketu (LC-DO-UdrzbovaPoziadavka, `Vyriesena`) nie. Nie je určené, čo nastaví „VUdrzbe“ (vznik ticketu? prevzatie?). | data-objects.yaml; ADR-003; lifecycles.yaml | otvorené | lifecycle, rules |
| F10 | **Chýbajú business rules, scenáre, stories a QR** pre tento Requirement (`acceptance_scenarios: []`; BR-001..005 a SC-001..017 sa týkajú iba R-EvidenciaServisnychTicketov). | requirements.yaml; business-rules.yaml; stories/ | chýba | – |
| F11 | **Chybný smer v `model_notes`.** actors-processes.yaml: „BP-AktualizaciaStavuIzby spúšťa aj BP-RiesenieZiadavky a BP-SpravaPobytuHosta“. Obrázok AU (aj architecture-context) ukazuje opačný smer: BP-RiesenieZiadavky a BP-SpravaPobytuHosta spúšťajú BP-AktualizaciaStavuIzby. | actors-processes.yaml vs. AU | FAIL (rozpor text vs. obrázok) | informatívne; opraví človek |
| F12 | **`service-realization.yaml`**: záznam má `business_service: null` ako kľúč riadku. Zodpovedá modelu (P6), ale schéma s null kľúčom je neštandardná. Voliteľne uviesť explicitnú poznámku o absencii BS. | service-realization.yaml | informatívne | – |
| F13 | **Technológia.** technology-context označuje kontext za applicable, AS-RealTimeStavIzieb nemá vlastný technologický element (TU neotvorené). Súvis s ART-HotelDb / SSW-PostgreSQL len cez IS (neotvorené). Deployable Artifact – not applicable potvrdí človek. | technology-context.yaml | UNKNOWN | contract |
| F14 | **Vlastník Requirementu.** `owner: ACT-PracovnikUdrzby`, hoci prínos má recepcia (STK-RecepciaZamestnanci, MOT – neotvorené). Len na potvrdenie. | requirements.yaml | informatívne | – |

## 4. Impact analysis

```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-AutomatickaAktualizaciaStavuIzby"
  specification_baseline: "0.2.0"
  reason: "Doplniť chýbajúce specifications (rules, lifecycle, scenarios, stories, QR) a označiť rozpory pred DESIGN_CONTRACT"
  affected:
    goals: ["G-RealTimePrehladStavuIzieb"]
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]   # druhý – len F7, neurčené
    business_processes: ["BP-AktualizaciaStavuIzby", "BP-VykonanieUdrzby"]
    business_services: []   # P6: model nemá BS pre BP-AktualizaciaStavuIzby
    application_services: ["AS-RealTimeStavIzieb", "AS-SpravaRezervaciiACheckIn"]   # druhá – F3
    application_components: ["ACOL-AktualnyStavIzieb", "AC-UdrzbaAServis", "AC-RecepciaARezervacie", "AC-ManazmentACenotvorba", "AI-RecepcneRozhranie"]   # F4
    interfaces_contracts: ["INT-003"]   # bez approved contractu
    data_objects: ["DO-StavIzby"]
    technology_elements: ["ART-HotelDb", "SSW-PostgreSQL", "TS-DatabazovaSluzba", "TS-HostingAplikacie"]   # neoverené (TU/IS/TECH neotvorené)
    work_packages_deliverables: []
    decisions: ["ADR-003"]   # iba čiastočne (vlastníctvo DO-StavIzby, hodnoty stavu); INT-003 nepokrýva
    scenarios: []
    tests: []
  open_questions: ["DEC-1..DEC-5", "F8", "F11", "F13"]
```

## 5. Navrhovaný výstup (proposed, nič nenahrádzajú)

### 5.1 Nezávislé drafty

**Glossary (návrh doplnenia):**
- „Real-time“ / „v reálnom čase“ – *definícia čaká na DEC-3*.
- „Vykonaná údržba“ – *definícia čaká na DEC-1* (ticket v stave `Vyriesena`? alebo potvrdenie pracovníka?).

**User story (draft, bez vymyslených pravidiel):**

```
US-DRAFT-003 – Aktuálny stav izby pre recepciu
R-AutomatickaAktualizaciaStavuIzby
Ako recepčný chcem vidieť aktuálny stav izby (pripravená / v údržbe),
aby som vedel, či izbu možno ponúknuť na ubytovanie.
Ako pracovník údržby chcem, aby sa stav izby po vykonanej údržbe aktualizoval v systéme,
aby recepcia nemusela stav zisťovať inou cestou.
Poznámka: znenie závisí od DEC-1 (kto a čo aktualizuje) a DEC-5 (kto stav číta).
```

**Gherkin scenáre (draft; sú podmienené, kým nie sú uzavreté DEC-1, DEC-3, DEC-5):**

```gherkin
  @SC-DRAFT-R2-01 @R-AutomatickaAktualizaciaStavuIzby @BP-AktualizaciaStavuIzby @depends:DEC-1
  Scenario: Izba je po vykonanej údržbe pripravená na ubytovanie
    Given izba má stav "VUdrzbe"
    When je údržba izby vykonaná
    Then stav izby je "Pripravena"
    And nastane udalosť "Izba pripravená na ubytovanie"
    # „je údržba vykonaná“ = spúšťač neurčený (F1, F9)

  @SC-DRAFT-R2-02 @R-AutomatickaAktualizaciaStavuIzby @depends:DEC-3,DEC-5
  Scenario: Recepčný vidí aktuálny stav izby
    Given stav izby sa zmenil
    When recepčný zobrazí stav izby
    Then recepčný vidí nový stav izby
    # „aktuálny“ – bez merateľného kritéria, kým nie je QR (F6); kto stav číta – F7

  @SC-DRAFT-R2-03 @R-AutomatickaAktualizaciaStavuIzby @depends:DEC-1
  Scenario: Údržba, ktorá nebola vykonaná, nezmení stav izby
    Given izba má stav "VUdrzbe"
    When údržba izby ešte nie je vykonaná
    Then stav izby zostane "VUdrzbe"
```

Negatívne scenáre pre neplatný prechod stavu, nedostupnosť a oprávnenie **nenavrhujem** – správanie nie je určené (F9; INT-003 nemá pravidlo pre chybu). Hodnoty stavu sú iba „Pripravena“ a „VUdrzbe“ (ADR-003).

### 5.2 Návrh doplnenia traceability (proposed riadky na ľudské zapracovanie)
- R-AutomatickaAktualizaciaStavuIzby → G-RealTimePrehladStavuIzieb (MOT – neoverené v tomto behu).
- R-AutomatickaAktualizaciaStavuIzby → BP-AktualizaciaStavuIzby → AS-RealTimeStavIzieb → ACOL-AktualnyStavIzieb (P1, P2; ACOL väzba z architecture-context).
- AS-RealTimeStavIzieb → INT-003; INT-003 → DO-StavIzby; R-AutomatickaAktualizaciaStavuIzby → SC-DRAFT-R2-01..03 (po DEC).
- Po DEC-1: BR-DRAFT (pozri nižšie) a LC-DO-StavIzby.
- V traceability.yaml chýbajú všetky trasy pre tento Requirement (existujú iba pre R-EvidenciaServisnychTicketov).

### 5.3 Rules / lifecycle / QR
Neprepisujem ich do návrhu. Hodnoty by boli vymyslené (kto mení stav, kedy, s akým oprávnením, s akou latenciou). Bude sa dať pripraviť po DEC-1, DEC-3, DEC-5.

## 6. Validation results

- PASS: P1–P9; ID R-AutomatickaAktualizaciaStavuIzby, AS-RealTimeStavIzieb, ACOL-AktualnyStavIzieb, INT-003, DO-StavIzby, BP-AktualizaciaStavuIzby, BO-StavIzby, ACT-PracovnikUdrzby, ADR-003 existujú a sú vzájomne konzistentné v spec.
- FAIL: F1 (Requirement vs. proces), F2 (AU väzba), F11 (smer v model_notes).
- UNKNOWN: F3, F4, F13; súlad MOT, SC, IS, TECH, TU, ACO (neotvorené).
- Otvorené: F5, F6, F7, F9, F10.
- Not applicable (potvrdí človek): deployable Artifact, reuse catalog, GAP Analysis.

## 7. Traceability summary

R-AutomatickaAktualizaciaStavuIzby ← AS-RealTimeStavIzieb (REQ) → Serving → BP-AktualizaciaStavuIzby (SR) ← ACT-PracovnikUdrzby. AS-RealTimeStavIzieb ← ACOL-AktualnyStavIzieb (SC, neotvorené) ⊃ AC-UdrzbaAServis | AC-RecepciaARezervacie | AC-ManazmentACenotvorba (AST). DO-StavIzby ← AC-UdrzbaAServis (ADR-003). Vetva Requirement → Business Rule → Scenario → test **neexistuje**.

## 8. DECISION REQUIRED

### DEC-1 – Mechanizmus aktualizácie a jej spúšťač (F1, F9)
**Kontext:** R-AutomatickaAktualizaciaStavuIzby, baseline 0.2.0, BP-AktualizaciaStavuIzby, BP-VykonanieUdrzby, DO-StavIzby, LC-DO-UdrzbovaPoziadavka.
**Čo specification neurčuje alebo v čom si odporuje:** Requirement žiada automatickú aktualizáciu, proces popisuje manuálnu aktualizáciu pracovníkom údržby a nie je určené, čo znamená „vykonaná údržba“.
**Možnosti:**
A. Systém mení stav izby sám pri udalosti (napr. prechod ticketu do `Vyriesena`); pracovník údržby nič neaktualizuje. Dôsledok: zmena textu BP-AktualizaciaStavuIzby a glossary; väzba na LC ticketu.
B. Pracovník údržby stav izby nastaví v systéme (ako popisuje proces); „automaticky“ znamená okamžité sprístupnenie ostatným, bez ručného prepisovania. Dôsledok: Requirement sa spresní; potrebné oprávnenie pracovníka údržby.
**Odporúčanie AI:** žiadne – ide o zmysel Requirementu.
**Otázka pre človeka:** Aktualizuje stav izby systém sám (A), alebo pracovník údržby a systém ho iba okamžite zverejní (B) – a čo presne ju spúšťa?
**Kam zapísať:** Requirement / Rule / actors-processes.yaml.

### DEC-2 – Zodpovedný komponent a práva zápisu (F3, F4)
**Kontext:** AS-RealTimeStavIzieb, AS-SpravaRezervaciiACheckIn, ACOL-AktualnyStavIzieb, AC-UdrzbaAServis, AC-RecepciaARezervacie, DO-StavIzby.
**Čo specification neurčuje alebo v čom si odporuje:** Služba je realizovaná kolaboráciou bez `responsibility`; DO-StavIzby vlastní AC-UdrzbaAServis, no iné komponenty kolaborácie a iná služba (AS-SpravaRezervaciiACheckIn) tiež obsluhujú aktualizáciu stavu.
**Možnosti:**
A. Jediným zapisovateľom DO-StavIzby je AC-UdrzbaAServis; ostatní komponenty cez neho (nová allowed dependency).
B. Viac komponentov zapisuje; treba určiť, ktoré hodnoty smie ktorý meniť a doplniť do components.yaml.
**Odporúčanie AI:** žiadne.
**Otázka pre človeka:** Ktorý komponent (komponenty) smie meniť DO-StavIzby a ktorá Application Service za to zodpovedá?
**Kam zapísať:** Contract / ADR / components.yaml (allowed_dependencies).

### DEC-3 – Real-time a komunikačný štýl INT-003 (F5, F6)
**Kontext:** INT-003, AS-RealTimeStavIzieb, ADR-002/ADR-003.
**Čo specification neurčuje alebo v čom si odporuje:** `communication_style: undecided`, bez ADR a bez definície „real-time“ (latencia, push/pull, správanie pri nedostupnosti).
**Možnosti:**
A. Synchrónne HTTP volanie (konzistentne s ADR-002 pre INT-001/002); „real-time“ = zmena je viditeľná pri nasledujúcom čítaní.
B. Asynchrónna udalosť/notifikácia; vyžaduje technologické rozhodnutie (broker nie je v Technology view).
**Odporúčanie AI:** žiadne.
**Otázka pre človeka:** Aký štýl a aké kritérium „v reálnom čase“ platí pre INT-003 (vrátane správania pri chybe)?
**Kam zapísať:** ADR / Quality requirement / Project policy.

### DEC-4 – Application Usage pre AS-RealTimeStavIzieb (F2)
**Kontext:** AU view B-01, SR view B-01.
**Čo specification neurčuje alebo v čom si odporuje:** AU nezobrazuje AS-RealTimeStavIzieb ani jej rozhranie; SR zobrazuje Serving na BP-AktualizaciaStavuIzby.
**Možnosti:**
A. Doplniť AS-RealTimeStavIzieb a jej Application Interface do AU (zmena modelu mimo AI).
B. Potvrdiť SR ako postačujúci zdroj a v spec označiť AU väzbu ako chýbajúcu v modeli.
**Otázka pre človeka:** Ktorým rozhraním (AI-RecepcneRozhranie?) sa AS-RealTimeStavIzieb sprístupňuje a ide o chýbajúci prvok AU, alebo je mimo rozsahu?
**Kam zapísať:** Model / Contract.

### DEC-5 – Konzument a rozsah (F7, F8)
**Kontext:** R-AutomatickaAktualizaciaStavuIzby, ACT-Recepcny, R-InteraktivnyKalendarObsadenosti, glossary „Stav izby“.
**Čo specification neurčuje alebo v čom si odporuje:** Rationale hovorí o prehľade recepcie, no žiadna interakcia ani pravidlo nepokrýva čítanie recepčným; hranica voči R-InteraktivnyKalendarObsadenosti nie je určená.
**Otázka pre človeka:** Čítajú stav izby recepční (a kto ďalší) v rozsahu tohto Requirementu a patrí obsadenosť izby mimo?
**Kam zapísať:** Requirement / Rule / interactions.yaml.

**Dodatočne na potvrdenie človekom:** F11 (oprava `model_notes`), F12, F13 (technology / not applicable), F14.

## 9. ADR

ADR-003 je Accepted, nemením. Po DEC-2 a DEC-3 odporúčam draft ADR pre INT-003 (komponentová zodpovednosť, komunikačný štýl) – zatiaľ nepripravujem, závisí od odpovedí. Návrh zmeny manifestu: žiadny.
