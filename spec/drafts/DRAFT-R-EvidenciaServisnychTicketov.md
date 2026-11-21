# DRAFT – R-EvidenciaServisnychTicketov

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, baseline spec 0.1.0, architektonický baseline B-01.
Neoverené: všetky obrázky B-01 majú status `draft`, `reviewed_by: null`; `architecture_model: null`. Údaje z modelu sú preto čítané len z `architecture-context.yaml` (draft, neoverený človekom) a nie sú potvrdené voči obrázkom v tomto drafte.

## 1. Inventár kontextu (kapitola 4 AGENTS.md)

| Položka | Stav | Zdroj / ID |
|---|---|---|
| Goal | nájdené | G-AutomatizaciaHotelovychProcesov, G-CentralizaciaUdajovAUloh (requirements.yaml). V MOT zobrazené aj G-DigitalnyZoznamUloh (ASM-ChybajucaEvidenciaPoziadaviek → G-DigitalnyZoznamUloh) – v `source_goals` chýba |
| Requirement | nájdené, draft | R-EvidenciaServisnychTicketov; `acceptance_scenarios: []` |
| Actors | nájdené | ACT-Recepcny, ACT-PracovnikUdrzby |
| Business Process | nájdené | BP-ZaevidovaniePoziadavky, BP-VykonanieUdrzby, BP-AktualizaciaStavuIzby (BP-RiesenieZiadavky je len v AU, nie v actors-processes.yaml) |
| Business Service | čiastočne | BS-ServisAUdrzbaIzieb (poskytuje len BP-VykonanieUdrzby) |
| Application Usage | **chýba v spec** | v kontexte: AS-ServisneTickety → Serving → BP-ZaevidovaniePoziadavky (SR); AS-SpravaUlohAPoziadaviekUdrzby → Serving → BP-VykonanieUdrzby (SR, AU) |
| Application Service / Component | nájdené | AS-ServisneTickety, AC-UdrzbaAServis (SC) |
| Service Realization | čiastočne | service-realization.yaml viaže BS-ServisAUdrzbaIzieb ↔ BP-VykonanieUdrzby ↔ AS-ServisneTickety, ale AS-ServisneTickety podľa SR obsluhuje BP-ZaevidovaniePoziadavky, nie BP-VykonanieUdrzby |
| Component responsibility / allowed dependencies | `allowed_dependencies: []`, `uses_services: []`, `owns_data_objects: []` – neurčené |
| Application Cooperation | INT-001 s `communication_style: "undecided"`, `decision: null` |
| Data Objects | DO-UdrzbovaPoziadavka (owner_component: null, sensitive_data: null), DO-StavIzby (owner null) |
| Business rules / invariants / lifecycle | **chýbajú** (business-rules.yaml, lifecycles.yaml prázdne) |
| Quality, security, privacy, audit | **chýbajú** (quality-requirements.yaml prázdne) |
| Scenarios | **chýbajú** (US-001.md, US-001.feature, business/scenarios prázdne) |
| ADR | len ADR-001-example (príklad, nie rozhodnutie pre túto zmenu) |
| Policy | contract-design-profile.yaml prázdny |
| Technology | technology-context.yaml draft: NODE-AplikacnyServer, NODE-DatabazovyServer, SSW-PostgreSQL, TS-HostingAplikacie, TS-DatabazovaSluzba; deployment.yaml prázdny. Súvis: DO-UdrzbovaPoziadavka → ART-HotelDb (IS). **Pozor:** SSW-PostgreSQL a „hotel.db" sú nepotvrdené (nezhoda názvu artefaktu so SQL DBMS) |
| GAP / reuse / implementation context | prázdne – neblokuje, ak sa nepoužije |

## 2. Rozpory a medzery

1. Requirement `realized_by: AS-ServisneTickety`, ale AS-SpravaUlohAPoziadaviekUdrzby realizuje iné Requirementy (R-PrepojenieAktualizacieUlohMedziOddeleniami, R-RealTimeAktualizaciaUloh) – hranica medzi nimi nie je určená.
2. Service Realization: vzťah AS-ServisneTickety ↔ BP-ZaevidovaniePoziadavky v kontexte existuje, v spec chýba; BS-ServisAUdrzbaIzieb viaže BP-VykonanieUdrzby, kým AS-ServisneTickety ho podľa SR neobsluhuje.
3. Neoverené z modelu: `R-EvidenciaServisnychTicketov → Realization → PRC-AutomatizovaneProcesyAUlohy` (pozn. v kontexte: „potvrdiť zámer").
4. Requirement hovorí o „sledovať ich spracovanie", no nie je určený životný cyklus ani stavy ticketu.
5. Owner Requirementu uvádza ACT-Recepcny aj ACT-PracovnikUdrzby; práva jednotlivých actors nie sú určené.
6. Medzi 2 Requirementmi (R-EvidenciaServisnychTicketov vs. R-CentralizovanyMonitorovaciATicketSystem) nie je vymedzený rozsah „ticket" (servisný vs. monitorovací, TS-MonitoringSystemu).
7. Vzťah ticketu k izbe/rezervácii: IS zobrazuje BO-Rezervacia – BO-ServisnyTicket (Association); BO-Izba nie je v kontexte, identifikácia izby v tickete nie je určená.

## 3. Impact analysis

```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-EvidenciaServisnychTicketov"
  specification_baseline: "0.1.0"
  reason: "Doplniť chýbajúce specification drafty pre evidenciu servisných ticketov"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh"]
    actors_roles: ["ACT-Recepcny", "ACT-PracovnikUdrzby"]
    business_processes: ["BP-ZaevidovaniePoziadavky", "BP-VykonanieUdrzby", "BP-AktualizaciaStavuIzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-ServisneTickety"]
    application_components: ["AC-UdrzbaAServis"]
    interfaces_contracts: []        # nerozhodnuté (DEC-01)
    data_objects: ["DO-UdrzbovaPoziadavka"]
    technology_elements: []         # nepotvrdené, pozri DEC-07
    work_packages_deliverables: []
    decisions: []
    scenarios: ["SC-DRAFT-001..005 (nižšie)"]
    tests: []
  open_questions: ["DEC-01..DEC-07"]
```

## 4. Draft user story (ID navrhnuté; nahrádza prázdny US-001 až po schválení)

**US-DRAFT-001** (R-EvidenciaServisnychTicketov; ACT-Recepcny; BP-ZaevidovaniePoziadavky)
Ako recepčný chcem zaevidovať nahlásenú požiadavku na údržbu izby ako servisný ticket, aby sa požiadavka nestratila a pracovník údržby ju mohol spracovať.

**US-DRAFT-002** (ACT-PracovnikUdrzby; BP-VykonanieUdrzby)
Ako pracovník údržby chcem vidieť servisné tickety a sledovať ich spracovanie, aby som vedel, ktorú údržbu mám vykonať.

## 5. Draft Gherkin scenarios (proposed; význam potvrdzuje owner Requirementu)

Hodnoty označené `<…>` sú otvorené – nie sú určené specification.

```gherkin
Feature: Evidencia servisných ticketov (DRAFT, R-EvidenciaServisnychTicketov)

  Scenario: SC-DRAFT-001 Zaevidovanie nahlásenej požiadavky (pozitívny)
    Given bola nahlásená požiadavka na údržbu izby
    When recepčný zaeviduje nahlásenú požiadavku
    Then existuje servisný ticket s údajmi nahlásenej požiadavky
    And servisný ticket je dostupný pracovníkovi údržby

  Scenario: SC-DRAFT-002 Zaevidovanie s chýbajúcimi povinnými údajmi (negatívny)
    Given bola nahlásená požiadavka na údržbu izby
    When recepčný zaeviduje požiadavku bez <povinný údaj – DEC-03>
    Then servisný ticket nie je vytvorený
    And recepčný je informovaný o chýbajúcom údaji

  Scenario: SC-DRAFT-003 Sledovanie spracovania ticketu (pozitívny)
    Given existuje zaevidovaný servisný ticket
    When pracovník údržby zmení spracovanie ticketu na <stav – DEC-02>
    Then recepčný vidí aktuálny stav spracovania servisného ticketu

  Scenario: SC-DRAFT-004 Neplatná zmena stavu ticketu (negatívny)
    Given servisný ticket je v stave <stav – DEC-02>
    When pracovník údržby sa pokúsi o nepovolený prechod stavu
    Then stav servisného ticketu sa nezmení
    And pracovník údržby je informovaný o zamietnutí

  Scenario: SC-DRAFT-005 Neoprávnený actor (negatívny)
    Given existuje servisný ticket
    When actor bez oprávnenia <DEC-04> sa pokúsi ticket zmeniť
    Then zmena nie je vykonaná
```

## 6. Návrh rules / invariants / lifecycle (iba proposed, bez schválenia)

Žiadne konkrétne pravidlo, stav ani prechod sa nenavrhujú – spec ich neurčuje a AGENTS.md zakazuje domýšľanie. Požadované záznamy (prázdne šablóny):

- `business-rules.yaml`: BR-DRAFT-001 *Servisný ticket vzniká zo nahlásenej požiadavky (BE-PoziadavkaNahlasena)* – odvodené z BP-ZaevidovaniePoziadavky, **proposed**; ostatné pravidlá (povinné údaje, jedinečnosť, uzavretie) – OPEN.
- `lifecycles.yaml`: stavy a prechody DO-UdrzbovaPoziadavka – OPEN (DEC-02).
- `data-objects.yaml`: owner_component DO-UdrzbovaPoziadavka – návrh AC-UdrzbaAServis (podľa Access v AST: AC-UdrzbaAServis → DO-UdrzbovaPoziadavka), vlastníctvo vs. prístup **nepotvrdené** (DEC-05); sensitive_data – OPEN.
- `service-realization.yaml`: doplniť Application Usage AS-ServisneTickety → BP-ZaevidovaniePoziadavky (z kontextu SR, nepotvrdené človekom).

## 7. Traceability (návrh)

| Requirement | Goal | Actor | Process | AS | AC | DO | Scenario |
|---|---|---|---|---|---|---|---|
| R-EvidenciaServisnychTicketov | G-AutomatizaciaHotelovychProcesov, G-CentralizaciaUdajovAUloh | ACT-Recepcny, ACT-PracovnikUdrzby | BP-ZaevidovaniePoziadavky, BP-VykonanieUdrzby | AS-ServisneTickety | AC-UdrzbaAServis | DO-UdrzbovaPoziadavka | SC-DRAFT-001..005 |

## 8. Validation results

- PASS: všetky použité ID existujú v `architecture-context.yaml` alebo spec súboroch (nie overené voči natívnemu modelu).
- UNKNOWN: súlad s obrázkami (neoverené človekom, žiadna vizuálna kontrola v tomto drafte), quality/security/audit/privacy, ADR, policy.

## 9. DECISION REQUIRED (zoznam)

Nezávislé drafty (user stories, scenarios, inventár) sú hotové. Contract a code závislé od nasledujúcich bodov sa negenerujú.

**DEC-01 – API vs. event**
Kontext: INT-001, AS-ServisneTickety, AC-UdrzbaAServis, B-01. Čo spec neurčuje: či je interakcia synchronous HTTP API alebo asynchronous event (`communication_style: undecided`).
A. HTTP API – jednoduché CRUD-like evidovanie. B. Event – asynchrónne oznámenie údržbe.
Odporúčanie AI: nie je podložené špecifikáciou; rozhodnutie je na človeku.
Otázka: Aký komunikačný štýl má INT-001? Zapísať: Contract + ADR + `interactions.yaml`.

**DEC-02 – Lifecycle ticketu** – Aké stavy a povolené prechody má servisný ticket (čo znamená „sledovať spracovanie")? A. Minimálny (zaevidovaný → spracovávaný → vykonaný). B. Iný zoznam určený vlastníkom. Zapísať: `lifecycles.yaml` / Rule.

**DEC-03 – Povinné údaje ticketu a väzba na izbu** – Ktoré údaje DO-UdrzbovaPoziadavka sú povinné a ako sa identifikuje izba (BO-Izba nie je v modeli)? Zapísať: Data Object / Rule.

**DEC-04 – Oprávnenia** – Kto smie vytvárať, meniť stav a čítať tickety (ACT-Recepcny, ACT-PracovnikUdrzby, iní)? Aká je authentication/authorization a audit (kto/kedy zmenil)? Zapísať: Rule / Quality requirement / Project policy.

**DEC-05 – Vlastníctvo dát** – Je AC-UdrzbaAServis owner DO-UdrzbovaPoziadavka (v AST je to Access)? Je DO-StavIzby vlastnený iným komponentom? Zapísať: `data-objects.yaml`.

**DEC-06 – Service Realization a rozsah AS** – Má AS-ServisneTickety obsluhovať BP-ZaevidovaniePoziadavky (SR) a aký je rozdiel voči AS-SpravaUlohAPoziadaviekUdrzby a R-CentralizovanyMonitorovaciATicketSystem? Potvrdiť aj BS pre BP-ZaevidovaniePoziadavky (v spec `provides_business_services: []`) a zámer PRC vs. Goal. Zapísať: Requirement / `service-realization.yaml`.

**DEC-07 – Technológia a error behavior** – Potvrdiť technologický kontext (PostgreSQL vs. „hotel.db", deployable Artifact; alebo not applicable), SLA, správanie pri nedostupnosti, opakovaní a súbehu (idempotency, duplicitné nahlásenie). Zapísať: Project policy / ADR / Quality requirement.

**ADR:** zatiaľ žiadny draft – závisí od DEC-01 (komunikačný pattern) a DEC-07 (technológia). Po rozhodnutí sa pripraví ADR so stavom Proposed.

Návrh zmeny manifestu: žiadny (draft je v registrovanom adresári `spec/drafts/`).
