> ZAPRACOVANÉ: DEC-1, DEC-2 a DEC-3 sú rozhodnuté v requirements.yaml (variant A); stories US-005/US-006, SC-033/SC-034, QR-005, glossary a traceability sú v spec. Nahrádza ho DRAFT-R-RealTimeAktualizaciaUloh-v2.md. Nepoužíva sa ako vstup.

# DRAFT – R-RealTimeAktualizaciaUloh

Stav: **DRAFT / Proposed** – nič nie je schválené. Mode: PREPARE_SPEC, specification baseline 0.3.0 (manifest `status: draft`), architektonický baseline B-01.
Autor: AI. Zapracovanie do autoritatívnych súborov a manifestu vykoná človek. Tento draft nie je vstup pre DESIGN_CONTRACT, kým nie sú uzavreté DEC-1 a DEC-2.

## 1. Pochopenie úlohy
Skontrolovať, čo pre R-RealTimeAktualizaciaUloh v spec chýba, a pripraviť iba draft chýbajúcich textových specifications, zoznam otázok a DECISION REQUIRED pre časti, ktoré nemožno určiť bez človeka.

## 2. Použité vstupy a ich stav
- `spec/manifest.yaml` – spec 0.3.0, status `draft`, baseline B-01; architecture views `approved` (Adriana).
- Textové podklady so zápisom `approved` (schválenie som neoverovala, preberám zápis): requirements.yaml (R-RealTimeAktualizaciaUloh: `approved`, `reviewed_by: Flóra`), components.yaml, service-realization.yaml, actors-processes.yaml, interactions.yaml, data-objects.yaml, lifecycles.yaml, business-rules.yaml (BR-001..005), quality-requirements.yaml (QR-001, QR-002), glossary.md, ADR-002, ADR-003, ADR-004, ADR-005, contract-design-profile.yaml, traceability.yaml, architecture-context.yaml (ručný súhrn, nie export zo Sparx EA).
- **Obrázky otvorené v tejto práci (B-01):** `B-01-motivation.png` (MOT), `B-01-requirements-realization.png` (REQ); v predchádzajúcej práci tejto session aj SR, AU, AST, ACO, BPC02 (rovnaký baseline, nanovo som ich neotvárala).
- **Neotvorené – UNKNOWN:** ORG, SC, BPC01/03/04, IS, TU, TECH. Tvrdenia z nich preberám iba z architecture-context.yaml.
- Nepoužité: staré drafty a zastarané reporty.

## 3. Overené voči obrázkom
| # | Tvrdenie | Obrázok | Výsledok |
|---|---|---|---|
| P1 | R-RealTimeAktualizaciaUloh existuje ako Requirement | MOT, REQ | PASS |
| P2 | Requirement realizuje **Principle** „Automatizované procesy a úlohy“ (nie Goal); Principle ovplyvňuje (++) Goals Automatizácia hotelových procesov, Centralizácia údajov a úloh, Digitálny zoznam úloh a požiadaviek, Priame prepojenie oddelení | MOT | PASS (väzba Requirement → Goal v modeli priamo nie je) |
| P3 | AS „Správa úloh a požiadaviek údržby“ realizuje R-RealTimeAktualizaciaUloh, R-PrepojenieAktualizacieUlohMedziOddeleniami aj R-EvidenciaServisnychTicketov | REQ | PASS |
| P4 | Správa úloh a požiadaviek údržby obsluhuje Vykonanie údržby a je pripojená k Recepčnému rozhraniu | AU, SR (predchádzajúca práca) | PASS |
| P5 | Requirement R-PrepojenieAktualizacieUlohMedziOddeleniami je v modeli (MOT, REQ), ale nie v requirements.yaml | MOT, REQ | PASS (nález G4) |
| P6 | Technology view obsahuje message broker | – | UNKNOWN; ADR-002 a ADR-005 uvádzajú, že B-01 ho neobsahuje (TECH som neotvorila) |

## 4. Kontrola povinného kontextu
| Položka | Stav |
|---|---|
| Goal | nepriamo: 4 Goals cez Principle PRC-AutomatizovaneProcesyAUlohy (MOT); `source_goals` v requirements.yaml ich uvádza, model priamu väzbu Requirement → Goal nezobrazuje (G8) |
| Requirement | je, `approved`, text: „Systém musí zabezpečiť real-time aktualizáciu úloh údržby.“ (jedna veta, bez rozsahu a bez významu „real-time“ a „úloha“) |
| Actor / Role | owner ACT-PracovnikUdrzby; kto aktualizáciu vidí, nie je určené (G3) |
| Business Process / Service | BP-VykonanieUdrzby a BS-ServisAUdrzbaIzieb existujú; k tomuto Requirementu nie sú viazané (`actors-processes.yaml` bez `requirements`); v SR je Requirement dopísaný k riadku BS-ServisAUdrzbaIzieb |
| Application Usage | AS-SpravaUlohAPoziadaviekUdrzby ↔ AI-RecepcneRozhranie, obsluhuje BP-VykonanieUdrzby (AU) |
| Application Service a Component | AS-SpravaUlohAPoziadaviekUdrzby, poskytuje AC-UdrzbaAServis (components.yaml) |
| Service Realization | existuje (service-realization.yaml, riadok BS-ServisAUdrzbaIzieb) |
| Application Structure / dependencies | AC-UdrzbaAServis: `allowed_dependencies: []`; zmena hraníc nie je navrhnutá |
| Integrácia | INT-002 (ACT-PracovnikUdrzby → AS-SpravaUlohAPoziadaviekUdrzby, synchronous, ADR-002/003); nová INT pre tento Requirement neexistuje |
| Data Objects | DO-UdrzbovaPoziadavka (ticket) s lifecycle LC-DO-UdrzbovaPoziadavka; DO pre „úlohu“ neexistuje |
| Rules | BR-001..005 (tickety) existujú; žiadne pravidlo nie je viazané na tento Requirement |
| Quality / security / audit | QR-001 (nedostupnosť), QR-002 (autentifikácia), BR-003 (audit zmien stavu ticketu); QR-003 je iba pre stav izby; žiadny QR o viditeľnosti zmeny ticketu |
| Scenarios | `acceptance_scenarios: []`; US-001/002 a SC-001..017 patria R-EvidenciaServisnychTicketov |
| ADR | ADR-002 (INT-001 synchronous REST, bez brokera), ADR-003, ADR-004 (Python, stdlib, in-memory), ADR-005 (iba stav izby); pre „real-time úlohy“ ADR nie je |
| Technology / deployment | technology-context.yaml hovorí o hostingu a databáze pre AC-HotelovaAplikacia a o ART-HotelDb pre údržbovú požiadavku; not applicable pre tento Requirement nie je potvrdené |
| Traceability | `R-RealTimeAktualizaciaUloh` nie je v traceability.yaml (0 výskytov) |
| Reuse catalog / GAP Analysis | reuse-catalog bez kandidátov, GAP Analysis NOT YET PERFORMED; Requirement sa na ne neodvoláva |

## 5. Chýbajúce informácie a rozpory
| # | Nález | Blokuje |
|---|---|---|
| G1 | „Úloha“ nie je definovaná. Glossary: servisný ticket – „nepoužívať ako synonymum: úloha“; model má AS „Správa úloh a požiadaviek údržby“ aj Goal „Digitálny zoznam úloh a požiadaviek“. Nie je jasné, či ide o servisný ticket, alebo o inú entitu (DO pre ňu neexistuje). | DEC-1: contract, rules, scenarios |
| G2 | „Real-time aktualizácia“ nemá význam. Pre stav izby bol význam rozhodnutý (DEC-3 v R-AutomatickaAktualizaciaStavuIzby: viditeľné pri najbližšom čítaní, bez push). Pre úlohy to rozhodnuté nie je; nie je určené, čo sa aktualizuje, pre koho, ani či sa vyžaduje push alebo event. | DEC-2: contract, QR, scenarios, ADR |
| G3 | Ak je „úloha“ servisný ticket, správanie už pokrývajú BR-001/BR-002, INT-002 a approved contract `servisne-tickety` (čítanie vždy vracia aktuálny stav). Chýba iba zápis významu a viditeľnosti ako QR a scenáre. Nie je určené, čo má tento Requirement pridať nad R-EvidenciaServisnychTicketov. | DEC-3 |
| G4 | Model (MOT, REQ) má aj R-PrepojenieAktualizacieUlohMedziOddeleniami s rovnakou AS a Principle; v requirements.yaml nie je. Rozsah oproti nemu nie je odlíšený (možný prekryv). | DEC-3 |
| G5 | Owner je ACT-PracovnikUdrzby, ale prínos „priame prepojenie oddelení“ (Goal) a „zlá komunikácia s recepciou“ (MOT) smeruje k recepčnému. Práva recepčného nad úlohami sú len z BR-001 (číta ticket, nemení stav). | DEC-3 |
| G6 | `acceptance_scenarios: []`, bez stories, pravidiel, QR, trás v traceability.yaml. | nič – drafty nižšie |
| G7 | BP-VykonanieUdrzby a BS-ServisAUdrzbaIzieb nemajú `requirements` s týmto Requirementom v actors-processes.yaml. | nič – na vedomie |
| G8 | `source_goals` majú 4 Goals, model realizuje Principle (v architecture-context je pri tejto väzbe otvorená otázka „potvrdiť zámer“). | nič – na vedomie majiteľa |
| G9 | Ak sa žiada push/event, B-01 Technology nemá broker (ADR-002; TECH neotvorené); potrebné by boli technologické rozhodnutie a ADR. | závisí od DEC-2 |
| G10 | Technology/deployment not applicable pre tento Requirement nie je zapísané. | nič – potvrdí človek |

## 6. Impact analysis
```yaml
change:
  mode: "PREPARE_SPEC"
  requirement: "R-RealTimeAktualizaciaUloh"
  specification_baseline: "0.3.0"
  reason: "Doplniť chýbajúce stories, rules, scenarios a traceability a pripraviť otázky pred DESIGN_CONTRACT"
  affected:
    goals: ["G-AutomatizaciaHotelovychProcesov", "G-CentralizaciaUdajovAUloh", "G-DigitalnyZoznamUloh", "G-PriamePrepojenieOddeleni"]   # cez PRC-AutomatizovaneProcesyAUlohy (MOT)
    actors_roles: ["ACT-PracovnikUdrzby", "ACT-Recepcny"]   # ACT-Recepcny podlieha DEC-3
    business_processes: ["BP-VykonanieUdrzby"]               # návrh na potvrdenie
    business_services: ["BS-ServisAUdrzbaIzieb"]
    application_services: ["AS-SpravaUlohAPoziadaviekUdrzby"]
    application_components: ["AC-UdrzbaAServis"]
    interfaces_contracts: ["INT-002"]   # approved contract servisne-tickety 0.1.1 sa nemení; nový contract závisí od DEC-1/DEC-2
    data_objects: ["DO-UdrzbovaPoziadavka"]   # podlieha DEC-1
    technology_elements: []   # not applicable nie je potvrdené (G10)
    work_packages_deliverables: []
    decisions: ["ADR-002", "ADR-003", "ADR-004"]
    scenarios: []             # návrhy v časti 7.2
    tests: []
  open_questions: ["DEC-1", "DEC-2", "DEC-3"]
```

## 7. Navrhovaný výstup (všetko proposed)

### 7.1 Nezávislé drafty (neriešia nerozhodnutý význam)
**Návrh traceability (proposed riadky):**
- G-AutomatizaciaHotelovychProcesov, G-CentralizaciaUdajovAUloh, G-DigitalnyZoznamUloh, G-PriamePrepojenieOddeleni → R-RealTimeAktualizaciaUloh („Goal spresnený Requirementom“, nepriamo cez PRC-AutomatizovaneProcesyAUlohy; MOT, overené).
- AS-SpravaUlohAPoziadaviekUdrzby → R-RealTimeAktualizaciaUloh (REQ, overené).
- AS-SpravaUlohAPoziadaviekUdrzby → AC-UdrzbaAServis (už je), AS-SpravaUlohAPoziadaviekUdrzby → BP-VykonanieUdrzby (už je).
- R-RealTimeAktualizaciaUloh → INT-002 až po DEC-1/DEC-2.

**Návrh doplnenia manifestu a ostatných súborov (rozhodne človek):** žiadna zmena manifestu; `requirements` pri BP-VykonanieUdrzby (G7) a poznámka k G8 patria človeku.

**Glossary (návrh):** po DEC-1 doplniť pojem „Úloha údržby“ (alebo vetu, že „úloha“ = servisný ticket) a odstrániť rozpor s poznámkou „nepoužívať ako synonymum: úloha“. Znenie sa nenavrhuje bez DEC-1.

### 7.2 Podmienené drafty (platia iba pre variant A v DEC-1 aj DEC-2; inak sa zahodia)
User story (proposed, závislá na DEC-1 A, DEC-2 A):
```
US-DRAFT-005 – Aktuálny stav servisného ticketu pre recepciu
Ako recepčný
chcem pri najbližšom zobrazení vidieť aktuálny stav servisného ticketu, ktorý spracováva pracovník údržby
aby som vedel, v akom stave je nahlásená požiadavka, bez dopytovania sa.
Väzby: R-RealTimeAktualizaciaUloh; ACT-Recepcny; BP-VykonanieUdrzby; AS-SpravaUlohAPoziadaviekUdrzby; INT-001; DO-UdrzbovaPoziadavka; BR-001; QR-DRAFT-005
```
Pozn.: väzba ACT-Recepcny na BP-VykonanieUdrzby nie je v modeli (BPC02: recepčný je priradený iba k Zaevidovaniu požiadavky); vychádza z BR-001.

Gherkin (draft; owner Requirementu potvrdzuje význam):
```gherkin
Feature: Aktuálny stav servisného ticketu (R-RealTimeAktualizaciaUloh)

  @SC-DRAFT-R3-01 @BR-001 @BR-002 @QR-DRAFT-005 @depends:DEC-1,DEC-2
  Scenario: Recepčný vidí zmenu stavu ticketu pri najbližšom zobrazení
    Given servisný ticket je v stave "Nahlasena"
    When pracovník údržby prevezme servisný ticket
    And recepčný si zobrazí servisný ticket
    Then recepčný vidí stav "Prijata"

  @SC-DRAFT-R3-02 @BR-001 @BR-002 @QR-DRAFT-005 @depends:DEC-1,DEC-2
  Scenario: Pracovník údržby vidí novo zaevidovaný ticket pri najbližšom zobrazení
    Given recepčný zaeviduje nahlásenú požiadavku
    When pracovník údržby si zobrazí zoznam servisných ticketov
    Then pracovník údržby vidí nový ticket v stave "Nahlasena"
```
SC-DRAFT-R3-02 sa prekrýva so SC-001 („dostupný pracovníkovi údržby“) a SC-014; SC-DRAFT-R3-01 s SC-007 a SC-003. Pozitívny aj negatívny príklad (nedostupnosť, oprávnenia) už pokrývajú SC-005, 009, 016, 017 a nové sa nenavrhujú (nič sa nepridáva, čo spec nepodporuje).

QR (proposed, závislá na DEC-2 A):
```yaml
quality_requirements_proposed:
  - id: "QR-DRAFT-005"
    category: "reliability"
    statement: >
      Zmena stavu servisného ticketu je viditeľná pri najbližšom čítaní recepčným aj pracovníkom
      údržby; push notifikácia sa nevyžaduje. Pri nedostupnosti platí QR-001.
    scenarios: ["SC-DRAFT-R3-01", "SC-DRAFT-R3-02"]
    requirements: ["R-RealTimeAktualizaciaUloh"]
```
Žiadne nové business rule, lifecycle, Data Object ani contract sa nenavrhuje: nad rámec BR-001..005 a LC-DO-UdrzbovaPoziadavka spec nič nepodporuje a nové by bolo domýšľanie.

## 8. Validation results
- PASS: ID R-RealTimeAktualizaciaUloh, AS-SpravaUlohAPoziadaviekUdrzby, AC-UdrzbaAServis, INT-002, DO-UdrzbovaPoziadavka, BP-VykonanieUdrzby, BS-ServisAUdrzbaIzieb, BR-001..005, QR-001, QR-002, ADR-002..005 existujú; P1–P5 voči obrázkom.
- Zaznamenané, nie opravené: G2/G3 (Requirement môže byť obsahovo pokrytý R-EvidenciaServisnychTicketov), G4 (R-PrepojenieAktualizacieUlohMedziOddeleniami mimo requirements.yaml), G1 (rozpor glossary „úloha“).
- UNKNOWN: ORG, SC, BPC01/03/04, IS, TU, TECH neotvorené; P6 (broker).
- Otvorené: DEC-1..DEC-3.
- Not applicable (navrhujem, potvrdí človek): reuse catalog a GAP Analysis; technológia a deployable Artifact, ak platí variant A v DEC-2.

## 9. Traceability summary
G-AutomatizaciaHotelovychProcesov / G-CentralizaciaUdajovAUloh / G-DigitalnyZoznamUloh / G-PriamePrepojenieOddeleni ← (Influence) PRC-AutomatizovaneProcesyAUlohy ← (Realization) R-RealTimeAktualizaciaUloh ← (Realization) AS-SpravaUlohAPoziadaviekUdrzby → Serving → BP-VykonanieUdrzby; AS-SpravaUlohAPoziadaviekUdrzby ← AC-UdrzbaAServis; INT-002 → AS-SpravaUlohAPoziadaviekUdrzby. Vetva Requirement → Rule → Scenario → test chýba; existuje iba ako podmienený návrh v 7.2.

## 10. DECISION REQUIRED

DECISION REQUIRED

**DEC-1 – Čo je „úloha údržby“**
Kontext: R-RealTimeAktualizaciaUloh, baseline 0.3.0, glossary (Servisný ticket), DO-UdrzbovaPoziadavka, AS-SpravaUlohAPoziadaviekUdrzby, G-DigitalnyZoznamUloh.
Čo specification neurčuje: či je „úloha“ ten istý pojem ako servisný ticket, alebo samostatná entita; glossary ich výslovne rozlišuje.
Možnosti:
A. Úloha údržby = servisný ticket (DO-UdrzbovaPoziadavka). Dôsledok: žiadny nový Data Object; glossary sa upraví; Requirement sa viaže na existujúce tickety a contract `servisne-tickety`.
B. Úloha je samostatná entita (nový Data Object, vlastník, lifecycle, pravidlá). Dôsledok: potrebný PREPARE_SPEC pre Data Object a rules, nový contract.
Odporúčanie AI: žiadne – ide o business význam; A je konzistentné s existujúcou AS a DO, ale nie je potvrdené.
Otázka pre človeka: Je „úloha údržby“ servisný ticket, alebo samostatná entita?
Kam zapísať rozhodnutie: Requirement + Glossary (a podľa odpovede Data Object).

**DEC-2 – Význam „real-time aktualizácie“ úloh**
Kontext: R-RealTimeAktualizaciaUloh; DEC-3 a ADR-005 (iba stav izby); ADR-002; QR-001; B-01 Technology.
Čo specification neurčuje: čo presne sa aktualizuje a komu, a či „real-time“ znamená viditeľnosť pri najbližšom čítaní, alebo aktívne doručenie (push/event).
Možnosti:
A. Rovnako ako pri stave izby: zmena je viditeľná pri najbližšom čítaní, bez push; synchronous REST. Dôsledok: bez nového ADR a technológie; approved contract nezmenený; doplní sa QR a scenáre.
B. Aktívne doručenie zmeny (push/event). Dôsledok: treba komunikačný štýl, ADR a pravdepodobne technológiu (B-01 nemá broker – neoverené, TECH neotvorené), nový contract alebo zmenu approved contractu (compatibility = ľudské rozhodnutie).
Odporúčanie AI: žiadne.
Otázka pre človeka: Znamená „real-time“ viditeľnosť pri najbližšom čítaní (A), alebo aktívne doručenie zmeny (B)?
Kam zapísať rozhodnutie: Requirement + QR (a pri B ADR).

**DEC-3 – Rozsah oproti existujúcim Requirementom a komu je aktualizácia určená**
Kontext: R-EvidenciaServisnychTicketov (approved contract servisne-tickety 0.1.1), R-PrepojenieAktualizacieUlohMedziOddeleniami (v modeli, nie v requirements.yaml), BR-001, BR-002.
Čo specification neurčuje: čo tento Requirement pridáva k už schválenému a či je prekrytý Requirementom „Prepojenie aktualizácie úloh medzi oddeleniami“; a či sa aktualizácia týka recepčného, pracovníka údržby alebo oboch.
Možnosti:
A. Requirement dopĺňa iba kvalitatívnu vlastnosť (viditeľnosť zmien) nad existujúce tickety pre ACT-Recepcny a ACT-PracovnikUdrzby; R-Prepojenie… sa rieši samostatne.
B. Requirement sa zlúči alebo zruší v prospech R-EvidenciaServisnychTicketov / R-Prepojenie… (zmena Requirementov rozhoduje človek).
C. Iný rozsah (špecifikuje človek).
Odporúčanie AI: žiadne.
Otázka pre človeka: Aký je rozsah Requirementu oproti R-EvidenciaServisnychTicketov a R-PrepojenieAktualizacieUlohMedziOddeleniami a pre ktoré actors platí?
Kam zapísať rozhodnutie: Requirement.

Po položení otázok nevytváram contract ani code závislý od odpovedí.

## 11. ADR
Žiadny nový ADR sa nepripravuje. Pri DEC-2 B by bol potrebný draft ADR o komunikačnom štýle (a prípadne technológii). ADR-002/003/004 nemením. Návrh zmeny manifestu: žiadny (draft je v `spec/drafts/` ako working).
