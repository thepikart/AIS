> ZASTARANÉ: otvorené body v tomto dokumente uzavreli ADR-003, ADR-004, contract-design-profile.yaml a data-objects.yaml. Nepoužíva sa ako vstup.

# DRAFT v3 – R-EvidenciaServisnychTicketov

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, spec baseline 0.1.0, architektonický baseline B-01.
Nahrádza DRAFT v2 (zastaraný: DEC-A..F sa medzitým zapísali do spec, pribudli BR-005, QR-002, SC-001..013, INT-002).

## 1. Použité vstupy a ich stav

- `spec/manifest.yaml` (baseline B-01, `architecture_model: null`, všetky views `approved`, reviewed_by Adriana).
- Overené voči obrázkom v tomto behu: Service Realization, Requirements Realization, Application Usage, Application Structure, Application Cooperation, BPC02. Technology view overený v behu v2. Ostatné views (MOT, ORG, SC, IS, TU, BPC01/03/04) v tomto behu **neotvorené – UNKNOWN**.
- Záznamy označené v súboroch ako `DEC-A..F` v components/data-objects/lifecycles/interactions/service-realization nemajú `status` ani odkaz na zaznamenané ľudské rozhodnutie. BR/QR/LC majú `status: proposed` (komentár: „delegovaná revízia, čaká na kontrolu človekom"). Považujem ich za **proposed, nie approved**.

## 2. Overené voči obrázkom (PASS)

- SR/BPC02: AS-ServisneTickety → Serving → BP-ZaevidovaniePoziadavky; AS-SpravaUlohAPoziadaviekUdrzby → Serving → BP-VykonanieUdrzby; BP-VykonanieUdrzby → Realization → BS-ServisAUdrzbaIzieb; ACT-Recepcny assigned na BP-ZaevidovaniePoziadavky (BPC02), ACT-PracovnikUdrzby na BP-VykonanieUdrzby a BP-AktualizaciaStavuIzby.
- REQ (aktualizovaný obrázok, 2. beh): AS-ServisneTickety aj AS-SpravaUlohAPoziadaviekUdrzby realizujú R-EvidenciaServisnychTicketov; AS-SpravaUlohAPoziadaviekUdrzby navyše R-PrepojenieAktualizacieUlohMedziOddeleniami a R-RealTimeAktualizaciaUloh. Zhodné s `requirements.yaml` a architecture-context.yaml.
- AST: AC-UdrzbaAServis má Access na DO-UdrzbovaPoziadavka a DO-StavIzby.
- BPC02: BP-VykonanieUdrzby aj BP-ZaevidovaniePoziadavky pristupujú k BO-ServisnyTicket.

## 3. Zostávajúce rozpory a medzery

| # | Nález | Dôkaz | Blokuje |
|---|---|---|---|
| N1 | ~~Rozpor v rozsahu Requirementu~~ **UZAVRETÉ (PASS).** Aktualizovaný REQ view aj `requirements.yaml` (`realized_by`: AS-ServisneTickety, AS-SpravaUlohAPoziadaviekUdrzby; scope_notes odstránené) a architecture-context.yaml teraz zahŕňajú spracovanie pracovníkom údržby. Zostáva len drobnosť: AS-SpravaUlohAPoziadaviekUdrzby realizuje aj R-PrepojenieAktualizacieUlohMedziOddeleniami a R-RealTimeAktualizaciaUloh – hranica rozsahu voči nim nie je určená (N14). | REQ view (aktualizovaný); requirements.yaml; architecture-context.yaml | – |
| N14 | Hranica rozsahu voči R-PrepojenieAktualizacieUlohMedziOddeleniami a R-RealTimeAktualizaciaUloh (rovnaká AS). Nie je určené, či tieto Requirementy pridávajú správanie nad rámec BR-002/003/005 a SC-003..013 (napr. real-time notifikácie recepčnému). | REQ view | informatívne; potvrdiť |
| N2 | **Chýba Application Usage/interface pre AS-ServisneTickety.** V AU view sa AS-ServisneTickety nezobrazuje vôbec; AI-RecepcneRozhranie je asociované iba s AS-SpravaUlohAPoziadaviekUdrzby (Správa rezervácií a Vyhľadávanie rezervácií tiež). INT-001 (ACT-Recepcny → AS-ServisneTickety) tak nemá v AU väzbu na rozhranie. Pre ACT-PracovnikUdrzby nie je v AU/AST žiadne Application Interface (DEV-TabletUdrzby je iba v Technology view). | AU, AST views; interactions.yaml | INT-001/INT-002 (contract) |
| N3 | **Business Service pre AS-ServisneTickety.** BS-ServisAUdrzbaIzieb realizuje v modeli iba BP-VykonanieUdrzby; BP-ZaevidovaniePoziadavky, ktorý AS-ServisneTickety obsluhuje, nerealizuje žiadnu Business Service. Väzba BS → AS-ServisneTickety v `service-realization.yaml` a traceability („supported_by") nie je v modeli zobrazená, je odvodená. US-001 uvádza BS-ServisAUdrzbaIzieb pri BP-ZaevidovaniePoziadavky. | SR, BPC02 views; service-realization.yaml; traceability.yaml; US-001.md | traceability, §9 checklist |
| N4 | **Application Cooperation.** AC-UdrzbaAServis je v ACO iba v Grouping „Hotelové služby" a komponovaná do AC-HotelovaAplikacia; neukazuje sa žiadna väzba na AC-IntegracnaBrana pre INT-001/INT-002. Cesta recepčného/pracovníka údržby (cez AC-HotelovaAplikacia alebo AC-IntegracnaBrana) a použitie NGINX nie je určená. | ACO view; ADR-002 | contract |
| N5 | **Vlastníctvo DO-StavIzby.** `owner_component: AC-UdrzbaAServis` je zapísané, ale AST zobrazuje iba Access, nie vlastníctvo; AC-RecepciaARezervacie Access na DO-StavIzby nemá. R-AutomatickaAktualizaciaStavuIzby (AS-RealTimeStavIzieb) tento DO tiež používa. Neurčené: overuje sa existencia izby pri vytvorení ticketu (SC-002 rieši iba chýbajúce číslo), je `DO-StavIzby.stav` enum? | data-objects.yaml; AST view | rozhodnutie DEC-C potvrdiť |
| N6 | **Identita actora.** BR-003 a `historia_stavov.kym` odkazujú na rolu (ACT-Recepcny \| ACT-PracovnikUdrzby); QR-002 žiada identitu z autentifikácie. Nie je určené, či sa zaznamenáva individuálny používateľ alebo iba rola, ani zdroj identity (v modeli nie je identity komponent). | data-objects.yaml; quality-requirements.yaml | contract (security) |
| N7 | **Chýbajúce negatívne scenáre.** BR-005 má iba súbežný prípad; chýba: neexistujúce číslo izby, zmena stavu ticketu v stave `Vyriesena` (koncový stav), nedostupnosť pri čítaní/zmene stavu pracovníkom údržby (QR-001 pokrýva iba vytvorenie recepčným), neprihlásený používateľ (QR-002). | lifecycles.yaml; QR-001/002; features | scenarios |
| N8 | **Kvalita Gherkin.** SC-010 a SC-003 majú rovnaký When; SC-013 mieša dva výsledky (stav + viditeľnosť pre recepčného – BR-001 viditeľnosť je tiež v SC-007); SC-012 „súčasne" je ťažko pozorovateľné bez definície. SC-001 „dostupný pracovníkovi údržby" závisí od N1/N2. | features | scenarios |
| N9 | **Business rules.** BR-001..005 sú v spec po slovensky, ale texty používajú `ACT-` ID namiesto glossary pojmov; `status: proposed`. BR-005 nešpecifikuje, čo vidí neúspešný pracovník (koncepčne rieši SC-012). Nie je pravidlo o povinných poliach (SC-002 ho implikuje). | business-rules.yaml | rules |
| N10 | **Nefunkčné/prevádzkové.** QR-001/002 sú `proposed`; chýba SLA/latencia, retencia auditu, potvrdenie `sensitive_data: false` pre voľný `popis`. | quality-requirements.yaml; data-objects.yaml | contract |
| N11 | **Lifecycle.** Všetky pravidlá (bez zrušenia, bez opätovného otvorenia, `Vyriesena` nespúšťa BP-AktualizaciaStavuIzby) sú `proposed`. Rozpor s `actors-processes.yaml`: pracovník údržby „po vykonaní aktualizuje stav izby" – potvrdiť, že mimo rozsah. | lifecycles.yaml; actors-processes.yaml | lifecycle |
| N12 | **Motivation.** R-EvidenciaServisnychTicketov realizuje Principle PRC-AutomatizovaneProcesyAUlohy, nie Goal (otvorená poznámka v kontexte); `source_goals` v requirements.yaml je odvodený. Views MOT neotvorený – UNKNOWN. | architecture-context.yaml | traceability |
| N13 | `contract-design-profile.yaml` je prázdny (verzovanie, error model, idempotency, autentifikácia). Potrebný pred DESIGN_CONTRACT, nie pre tento režim. `deployment.yaml`, reuse-catalog, gap-analysis, implementation-context neboli posudzované – not applicable potvrdí človek. | policies/ | DESIGN_CONTRACT |

## 4. Impact analysis

```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-EvidenciaServisnychTicketov"
  specification_baseline: "0.1.0"
  reason: "Aktualizovať draft po zapracovaní DEC-A..F a nájsť zostávajúce rozpory"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh"]
    actors_roles: ["ACT-Recepcny", "ACT-PracovnikUdrzby"]
    business_processes: ["BP-ZaevidovaniePoziadavky", "BP-VykonanieUdrzby", "BP-AktualizaciaStavuIzby"]
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-ServisneTickety", "AS-SpravaUlohAPoziadaviekUdrzby"]   # druhá – pozri N1
    application_components: ["AC-UdrzbaAServis", "AC-HotelovaAplikacia", "AC-IntegracnaBrana"]   # posledné dve – pozri N4
    interfaces_contracts: ["INT-001", "INT-002"]   # iba interactions.yaml; approved contract neexistuje
    data_objects: ["DO-UdrzbovaPoziadavka", "DO-StavIzby"]
    technology_elements: ["NODE-AplikacnyServer", "NODE-DatabazovyServer", "SSW-PostgreSQL", "TS-HostingAplikacie", "TS-DatabazovaSluzba"]
    work_packages_deliverables: []
    decisions: ["ADR-002"]
    scenarios: ["SC-001..SC-013"]
    tests: []
  open_questions: ["DEC-2..DEC-5 nižšie (DEC-1 uzavreté)", "N14"]
```

## 5. Navrhovaný výstup (nezávislé drafty, proposed)

### 5.1 Návrh scenárov (SC-DRAFT-014.., nič nenahrádzajú)

```gherkin
  @SC-DRAFT-014 @R-EvidenciaServisnychTicketov @BR-002
  Scenario: Zmena stavu uzavretého ticketu
    Given servisný ticket je v stave "Vyriesena"
    When pracovník údržby sa pokúsi zmeniť stav servisného ticketu
    Then stav servisného ticketu sa nezmení
    And pracovník údržby je informovaný o zamietnutí neplatného prechodu

  @SC-DRAFT-015 @R-EvidenciaServisnychTicketov @QR-001
  Scenario: Nedostupná evidencia pri zmene stavu
    Given služba správy servisných ticketov je dočasne nedostupná
    When pracovník údržby prevezme servisný ticket
    Then pracovník údržby je informovaný o chybe
    And stav servisného ticketu sa nezmení
    # závisí od DEC-5 (správanie pri nedostupnosti pre INT-002 nie je v QR-001)

  @SC-DRAFT-016 @R-EvidenciaServisnychTicketov @QR-002
  Scenario: Neprihlásený používateľ nemôže pracovať s ticketom
    Given používateľ nie je prihlásený
    When sa pokúsi zobraziť servisný ticket
    Then prístup je zamietnutý
    # mechanizmus autentifikácie neurčený (DEC-5)
```

Otvorené (nenavrhujem znenie, kým nie je rozhodnutie): neexistujúce číslo izby (N5/DEC-4).
Návrh úprav: SC-013 rozdeliť na prechod a viditeľnosť pre recepčného (BR-001 už kryje SC-007); SC-010 spojiť s SC-003 alebo ponechať a zjednotiť When; „súčasne" v SC-012 definovať ako dva pokusy bez ohľadu na poradie.

### 5.2 Návrh doplnenia traceability (proposed riadky na ľudské zapracovanie)
- BR-002 → SC-DRAFT-014; QR-001 → SC-DRAFT-015; QR-002 → SC-DRAFT-016.
- Po rozhodnutí DEC-2: väzba AS-ServisneTickety / AS-SpravaUlohAPoziadaviekUdrzby → AI-RecepcneRozhranie (alebo iné rozhranie) v interactions.yaml.
- Po rozhodnutí DEC-3: oprava väzieb BS-ServisAUdrzbaIzieb ↔ AS-ServisneTickety v service-realization.yaml / traceability.yaml.

## 6. Validation results

- PASS: ID R-, BR-001..005, QR-001/002, SC-001..013, INT-001/002, ADR-002, LC-DO-UdrzbovaPoziadavka, DO-, AC-, AS-, BP-, BS-, ACT- existujú a sú vzájomne konzistentné v requirements/business-rules/US-001/US-002/traceability (každý SC-001..013 je v niektorej US a v traceability).
- PASS: ADR-002 Accepted; Technology view neukazuje broker (overené v v2).
- PASS: N1 uzavreté (Requirement ↔ AS-SpravaUlohAPoziadaviekUdrzby zhodné v REQ view, requirements.yaml, architecture-context.yaml).
- FAIL: N2, N3 (konkrétny rozpor s modelom/medzi spec).
- UNKNOWN: N4–N6, N12, N14, súlad ostatných views; ľudské potvrdenie DEC-A..F.
- Not applicable (potvrdí človek): deployable Artifact, reuse catalog, GAP Analysis.

## 7. DECISION REQUIRED

**DEC-1 – UZAVRETÉ** (rozsah Requirementu zahŕňa spracovanie pracovníkom údržby; zapísané v aktualizovanom REQ view a `requirements.yaml`). Zostáva len informatívna otázka N14 (hranica voči R-PrepojenieAktualizacieUlohMedziOddeleniami a R-RealTimeAktualizaciaUloh) – potvrdiť, že tieto Requirementy nepridávajú správanie do tohto rozsahu.

**DEC-2 – Rozhranie pre INT-001/INT-002 (N2, N4)**
Ktorý Application Interface a ktorá cesta (AC-HotelovaAplikacia / AC-IntegracnaBrana) sprístupňuje AS-ServisneTickety recepčnému a AS-SpravaUlohAPoziadaviekUdrzby pracovníkovi údržby? A. AI-RecepcneRozhranie pre oboch (doplniť AU väzbu pre AS-ServisneTickety; pre pracovníka údržby doplniť rozhranie/zariadenie). B. Samostatné rozhranie pre údržbu. Zmena modelu je mimo AI.
Zapísať: interactions.yaml / Contract.

**DEC-3 – Business Service pre BP-ZaevidovaniePoziadavky (N3)**
Je prijateľné, že AS-ServisneTickety podporuje BS-ServisAUdrzbaIzieb iba odvodene (cez trigger BP-Zaevidovanie → BP-Vykonanie)? A. Ponechať a v service-realization.yaml označiť väzbu ako odvodenú. B. Doplniť do modelu realizáciu BS procesom BP-ZaevidovaniePoziadavky (zmena modelu).
Zapísať: service-realization.yaml / model.

**DEC-4 – DO-StavIzby (N5)**
Overuje sa existencia izby pri vytvorení ticketu a aký je zoznam hodnôt `DO-StavIzby.stav`? Vlastníctvo AC-UdrzbaAServis potvrdiť (AST ukazuje iba Access; AS-RealTimeStavIzieb tiež pracuje so stavom izby).
Zapísať: data-objects.yaml / Rule / Scenario.

**DEC-5 – Identita, autentifikácia, SLA, audit (N6, N10)**
Zaznamenáva sa individuálny používateľ alebo rola? Aký je zdroj identity, retencia auditu, latencia, správanie INT-002 pri nedostupnosti, potvrdenie `sensitive_data: false`? Zapísať: Quality requirement / Project policy (contract-design-profile.yaml).

Dodatočne na potvrdenie človekom: status DEC-A..F zapísaných v spec (kto rozhodol), N11 a N12.

## 8. Traceability summary

R-EvidenciaServisnychTicketov → BP-ZaevidovaniePoziadavky → AS-ServisneTickety → AC-UdrzbaAServis (OK podľa SR/AST). Vetva BP-VykonanieUdrzby → AS-SpravaUlohAPoziadaviekUdrzby → INT-002 → BR-002/003/005 → SC-003/004/006/009/010/012/013 je po uzavretí N1 konzistentná s REQ view (AS realizuje Requirement); ostáva DEC-2 a DEC-5. Väzba na Goals je cez PRC-AutomatizovaneProcesyAUlohy v modeli (N12).

## 9. ADR

ADR-002 Accepted, nemením. Možný ADR draft po DEC-2 (integračná cesta/komponentová hranica) a DEC-5 (security) – zatiaľ nepripravujem, závisia od odpovedí. Návrh zmeny manifestu: žiadny.
